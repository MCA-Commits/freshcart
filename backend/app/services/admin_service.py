"""Read-only analytics and reporting queries for the Admin Dashboard over MongoDB."""
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from bson import ObjectId
from pymongo.database import Database

LOCAL_TZ = ZoneInfo("Asia/Kolkata")
ACTIVE_DAYS = 30
CANCELLED = "cancelled"


def today_local() -> date:
    return datetime.now(LOCAL_TZ).date()


def to_local_date(value: datetime | None) -> date:
    if value is None:
        return today_local()
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(LOCAL_TZ).date()


def ensure_utc(value: datetime | None) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def day_start_utc(day: date) -> datetime:
    return datetime(day.year, day.month, day.day, tzinfo=LOCAL_TZ).astimezone(timezone.utc)


def money(value) -> float:
    return round(float(value or 0), 2)


def _order_status(order: dict) -> str:
    return str(order.get("orderStatus") or order.get("status") or "pending").lower()


def _order_total(order: dict) -> float:
    return float(order.get("totalAmount") or order.get("total_amount") or 0)


def _customer_filter() -> dict:
    return {"role": {"$ne": "admin"}}


def orders_between(db: Database, start: date, end: date) -> list[dict]:
    start_utc = day_start_utc(start)
    end_utc = day_start_utc(end + timedelta(days=1))
    return list(
        db.orders.find({"createdAt": {"$gte": start_utc, "$lt": end_utc}})
    )


def overview(db: Database) -> dict:
    total_customers = db.users.count_documents(_customer_filter())
    cutoff_30d = datetime.now(timezone.utc) - timedelta(days=ACTIVE_DAYS)
    new_customers = db.users.count_documents(
        {**_customer_filter(), "createdAt": {"$gte": cutoff_30d}}
    )

    all_orders = list(db.orders.find({}, {"orderStatus": 1, "status": 1, "totalAmount": 1, "total_amount": 1}))
    non_cancelled = [o for o in all_orders if _order_status(o) != CANCELLED]
    cancelled_orders = len(all_orders) - len(non_cancelled)
    total_orders = len(non_cancelled)
    total_revenue = money(sum(_order_total(o) for o in non_cancelled))

    today = today_local()
    todays = [o for o in orders_between(db, today, today) if _order_status(o) != CANCELLED]
    revenue_today = money(sum(_order_total(o) for o in todays))

    return {
        "total_customers": total_customers,
        "new_customers_30d": new_customers,
        "total_orders": total_orders,
        "cancelled_orders": cancelled_orders,
        "total_revenue": total_revenue,
        "average_order_value": money(total_revenue / total_orders) if total_orders else 0.0,
        "orders_today": len(todays),
        "revenue_today": revenue_today,
    }


def order_status(db: Database) -> list[dict]:
    counts: dict[str, int] = defaultdict(int)
    for order in db.orders.find({}, {"orderStatus": 1, "status": 1}):
        counts[_order_status(order)] += 1
    rows = [{"status": s, "count": c} for s, c in counts.items()]
    rows.sort(key=lambda r: (-r["count"], r["status"]))
    return rows


def top_products(db: Database, limit: int = 5) -> list[dict]:
    totals: dict[str, dict] = {}
    for order in db.orders.find({}, {"orderStatus": 1, "status": 1, "products": 1}):
        if _order_status(order) == CANCELLED:
            continue
        for item in order.get("products", []):
            name = item.get("productName") or item.get("name") or "Product"
            qty = int(item.get("quantity", 0))
            rev = float(item.get("price", 0)) * qty
            entry = totals.setdefault(name, {"name": name, "quantity": 0, "revenue": 0.0})
            entry["quantity"] += qty
            entry["revenue"] += rev

    ranked = sorted(totals.values(), key=lambda x: (-x["quantity"], x["name"]))[:limit]
    return [{**item, "revenue": money(item["revenue"])} for item in ranked]


def bucket_start(day: date, period: str) -> date:
    if period == "weekly":
        return day - timedelta(days=day.weekday())
    if period == "monthly":
        return day.replace(day=1)
    return day


def next_bucket(start: date, period: str) -> date:
    if period == "weekly":
        return start + timedelta(days=7)
    if period == "monthly":
        return (start + timedelta(days=32)).replace(day=1)
    return start + timedelta(days=1)


def report(db: Database, period: str, start: date, end: date) -> dict:
    buckets: dict[date, dict] = {}
    cursor = bucket_start(start, period)
    while cursor <= end:
        buckets[cursor] = {
            "period_start": cursor.isoformat(),
            "orders": 0,
            "cancelled": 0,
            "revenue": 0.0,
            "customers": set(),
        }
        cursor = next_bucket(cursor, period)

    for order in orders_between(db, start, end):
        key = bucket_start(to_local_date(order.get("createdAt")), period)
        row = buckets.get(key)
        if row is None:
            continue
        if _order_status(order) == CANCELLED:
            row["cancelled"] += 1
        else:
            row["orders"] += 1
            row["revenue"] += _order_total(order)
            if order.get("userId"):
                row["customers"].add(str(order["userId"]))

    everyone = set().union(*(r["customers"] for r in buckets.values())) if buckets else set()
    rows = [
        {**r, "revenue": money(r["revenue"]), "customers": len(r["customers"])}
        for r in buckets.values()
    ]
    return {
        "period": period,
        "from": start.isoformat(),
        "to": end.isoformat(),
        "rows": rows,
        "totals": {
            "orders": sum(r["orders"] for r in rows),
            "cancelled": sum(r["cancelled"] for r in rows),
            "revenue": money(sum(r["revenue"] for r in rows)),
            "customers": len(everyone),
        },
    }


def _customer_stats(db: Database) -> dict[ObjectId, dict]:
    stats: dict[ObjectId, dict] = {}
    for order in db.orders.find({}, {"userId": 1, "orderStatus": 1, "status": 1, "totalAmount": 1, "total_amount": 1, "createdAt": 1}):
        if _order_status(order) == CANCELLED:
            continue
        uid = order.get("userId")
        if not uid:
            continue
        created_at = ensure_utc(order.get("createdAt"))
        entry = stats.setdefault(uid, {"order_count": 0, "total_spent": 0.0, "last_order_at": None})
        entry["order_count"] += 1
        entry["total_spent"] += _order_total(order)
        if entry["last_order_at"] is None or created_at > entry["last_order_at"]:
            entry["last_order_at"] = created_at
    return stats


def _serialize_customer(user: dict, stats: dict | None, cutoff: datetime) -> dict:
    last_order_at = stats["last_order_at"] if stats else None
    if last_order_at is None:
        activity = "no_orders"
    elif last_order_at >= cutoff:
        activity = "active"
    else:
        activity = "inactive"
    return {
        "id": str(user["_id"]),
        "name": user.get("name", "Customer"),
        "email": user.get("email", ""),
        "phone": user.get("phone", ""),
        "joined": to_local_date(user.get("createdAt")).isoformat(),
        "order_count": stats["order_count"] if stats else 0,
        "total_spent": money(stats["total_spent"]) if stats else 0.0,
        "last_order": to_local_date(last_order_at).isoformat() if last_order_at else None,
        "activity": activity,
    }


def list_customers(
    db: Database,
    search: str = "",
    activity: str = "all",
    page: int = 1,
    size: int = 10,
) -> dict:
    stats_map = _customer_stats(db)
    cutoff = datetime.now(timezone.utc) - timedelta(days=ACTIVE_DAYS)
    term = search.strip().lower()

    customers = []
    for user in db.users.find(_customer_filter()).sort([("name", 1), ("_id", 1)]):
        serialized = _serialize_customer(user, stats_map.get(user["_id"]), cutoff)
        if term and (
            term not in serialized["name"].lower()
            and term not in serialized["email"].lower()
            and term not in (serialized["phone"] or "").lower()
        ):
            continue
        if activity != "all" and serialized["activity"] != activity:
            continue
        customers.append(serialized)

    total = len(customers)
    start_idx = (page - 1) * size
    items = customers[start_idx : start_idx + size]
    return {"total": total, "page": page, "size": size, "items": items}


def customer_detail(db: Database, customer_id: str) -> dict | None:
    if not ObjectId.is_valid(customer_id):
        return None
    oid = ObjectId(customer_id)
    user = db.users.find_one({"_id": oid, **_customer_filter()})
    if not user:
        return None
    stats_map = _customer_stats(db)
    cutoff = datetime.now(timezone.utc) - timedelta(days=ACTIVE_DAYS)
    profile = _serialize_customer(user, stats_map.get(oid), cutoff)
    recent = list(
        db.orders.find({"userId": oid}).sort([("createdAt", -1)]).limit(10)
    )
    profile["recent_orders"] = [
        {
            "id": o.get("orderId") or str(o["_id"])[-6:],
            "status": _order_status(o),
            "total": money(_order_total(o)),
            "date": to_local_date(o.get("createdAt")).isoformat(),
        }
        for o in recent
    ]
    return profile


def recent_orders(db: Database, limit: int = 5) -> list[dict]:
    rows = list(db.orders.find().sort([("createdAt", -1), ("_id", -1)]).limit(limit))
    user_ids = [o["userId"] for o in rows if o.get("userId")]
    users_by_id = {
        u["_id"]: u.get("name", "Customer")
        for u in db.users.find({"_id": {"$in": user_ids}}, {"name": 1})
    }
    return [
        {
            "id": o.get("orderId") or str(o["_id"])[-6:],
            "customer": users_by_id.get(o.get("userId"), "Customer"),
            "status": _order_status(o),
            "total": money(_order_total(o)),
            "date": to_local_date(o.get("createdAt")).isoformat(),
        }
        for o in rows
    ]


def segments(db: Database) -> dict:
    counts = {"active": 0, "inactive": 0, "no_orders": 0}
    stats_map = _customer_stats(db)
    cutoff = datetime.now(timezone.utc) - timedelta(days=ACTIVE_DAYS)
    for user in db.users.find(_customer_filter(), {"_id": 1, "name": 1, "email": 1, "createdAt": 1}):
        activity = _serialize_customer(user, stats_map.get(user["_id"]), cutoff)["activity"]
        counts[activity] = counts.get(activity, 0) + 1
    return counts


def dashboard(db: Database, days: int) -> dict:
    end = today_local()
    start = end - timedelta(days=days - 1)
    current = report(db, "daily", start, end)
    previous = report(db, "daily", start - timedelta(days=days), start - timedelta(days=1))
    return {
        "days": days,
        "from": current["from"],
        "to": current["to"],
        "overview": overview(db),
        "current": current["totals"],
        "previous": previous["totals"],
        "series": current["rows"],
        "status": order_status(db),
        "top_products": top_products(db, 5),
        "recent_orders": recent_orders(db),
        "segments": segments(db),
    }
