"""Business logic. Read-only queries over the shared tables."""
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import and_, func, or_, select

from .config import ACTIVE_DAYS, LOCAL_TZ
from .tables import order_items, orders, products, users

CANCELLED = "cancelled"
not_cancelled = func.lower(orders.c.status) != CANCELLED
is_customer = users.c.role == "customer"


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def today_local() -> date:
    return datetime.now(LOCAL_TZ).date()


def to_local_date(utc_value: datetime) -> date:
    return utc_value.replace(tzinfo=timezone.utc).astimezone(LOCAL_TZ).date()


def day_start_utc(day: date) -> datetime:
    local = datetime(day.year, day.month, day.day, tzinfo=LOCAL_TZ)
    return local.astimezone(timezone.utc).replace(tzinfo=None)


def money(value) -> float:
    return round(float(value or 0), 2)


def orders_between(db, start: date, end: date):
    """Orders placed from start to end (local dates, both included)."""
    return db.execute(
        select(orders.c.user_id, orders.c.status, orders.c.total_amount, orders.c.created_at)
        .where(orders.c.created_at >= day_start_utc(start),
               orders.c.created_at < day_start_utc(end + timedelta(days=1)))
    ).all()


def overview(db) -> dict:
    total_customers = db.scalar(select(func.count()).select_from(users).where(is_customer))
    total_orders, revenue = db.execute(
        select(func.count(), func.sum(orders.c.total_amount)).where(not_cancelled)
    ).one()
    cancelled = db.scalar(select(func.count()).select_from(orders)
                          .where(func.lower(orders.c.status) == CANCELLED))
    today = today_local()
    todays = [o for o in orders_between(db, today, today) if o.status.lower() != CANCELLED]
    new_customers = db.scalar(select(func.count()).select_from(users).where(
        is_customer, users.c.created_at >= utc_now() - timedelta(days=ACTIVE_DAYS)))
    return {
        "total_customers": total_customers,
        "new_customers_30d": new_customers,
        "total_orders": total_orders,
        "cancelled_orders": cancelled,
        "total_revenue": money(revenue),
        "average_order_value": money(float(revenue or 0) / total_orders) if total_orders else 0,
        "orders_today": len(todays),
        "revenue_today": money(sum(o.total_amount for o in todays)),
    }


def order_status(db) -> list[dict]:
    status = func.lower(orders.c.status)
    rows = db.execute(select(status, func.count()).group_by(status).order_by(func.count().desc())).all()
    return [{"status": s, "count": c} for s, c in rows]


def top_products(db, limit: int) -> list[dict]:
    quantity = func.sum(order_items.c.quantity)
    rows = db.execute(
        select(products.c.name, quantity, func.sum(order_items.c.quantity * order_items.c.unit_price))
        .select_from(order_items.join(orders).join(products))
        .where(not_cancelled)
        .group_by(products.c.id, products.c.name)
        .order_by(quantity.desc(), products.c.name)
        .limit(limit)
    ).all()
    return [{"name": n, "quantity": q, "revenue": money(r)} for n, q, r in rows]


def bucket_start(day: date, period: str) -> date:
    if period == "weekly":
        return day - timedelta(days=day.weekday())  # Monday
    if period == "monthly":
        return day.replace(day=1)
    return day


def next_bucket(start: date, period: str) -> date:
    if period == "weekly":
        return start + timedelta(days=7)
    if period == "monthly":
        return (start + timedelta(days=32)).replace(day=1)
    return start + timedelta(days=1)


def report(db, period: str, start: date, end: date) -> dict:
    """Sales per day, week or month. Empty periods appear with zeros."""
    buckets = {}
    cursor = bucket_start(start, period)
    while cursor <= end:
        buckets[cursor] = {"period_start": cursor.isoformat(), "orders": 0, "cancelled": 0,
                           "revenue": 0.0, "customers": set()}
        cursor = next_bucket(cursor, period)

    for o in orders_between(db, start, end):
        row = buckets[bucket_start(to_local_date(o.created_at), period)]
        if o.status.lower() == CANCELLED:
            row["cancelled"] += 1
        else:
            row["orders"] += 1
            row["revenue"] += float(o.total_amount)
            row["customers"].add(o.user_id)

    everyone = set().union(*(r["customers"] for r in buckets.values())) if buckets else set()
    rows = [{**r, "revenue": money(r["revenue"]), "customers": len(r["customers"])}
            for r in buckets.values()]
    return {
        "period": period, "from": start.isoformat(), "to": end.isoformat(), "rows": rows,
        "totals": {"orders": sum(r["orders"] for r in rows),
                   "cancelled": sum(r["cancelled"] for r in rows),
                   "revenue": money(sum(r["revenue"] for r in rows)),
                   "customers": len(everyone)},
    }


def _customer_query():
    """One row per customer with order count, spend and last order (cancelled excluded)."""
    stats = (select(orders.c.user_id,
                    func.count().label("order_count"),
                    func.sum(orders.c.total_amount).label("total_spent"),
                    func.max(orders.c.created_at).label("last_order_at"))
             .where(not_cancelled).group_by(orders.c.user_id).subquery())
    query = (select(users.c.id, users.c.name, users.c.email, users.c.phone, users.c.created_at,
                    stats.c.order_count, stats.c.total_spent, stats.c.last_order_at)
             .select_from(users.outerjoin(stats, stats.c.user_id == users.c.id))
             .where(is_customer))
    return query, stats


def _customer(row) -> dict:
    if row.last_order_at is None:
        activity = "no_orders"
    elif row.last_order_at >= utc_now() - timedelta(days=ACTIVE_DAYS):
        activity = "active"
    else:
        activity = "inactive"
    return {
        "id": row.id, "name": row.name, "email": row.email, "phone": row.phone,
        "joined": to_local_date(row.created_at).isoformat(),
        "order_count": row.order_count or 0,
        "total_spent": money(row.total_spent),
        "last_order": to_local_date(row.last_order_at).isoformat() if row.last_order_at else None,
        "activity": activity,
    }


def list_customers(db, search: str, activity: str, page: int, size: int) -> dict:
    query, stats = _customer_query()
    if search:
        query = query.where(or_(users.c.name.icontains(search, autoescape=True),
                                users.c.email.icontains(search, autoescape=True),
                                users.c.phone.icontains(search, autoescape=True)))
    cutoff = utc_now() - timedelta(days=ACTIVE_DAYS)
    conditions = {"active": stats.c.last_order_at >= cutoff,
                  "inactive": and_(stats.c.last_order_at.is_not(None), stats.c.last_order_at < cutoff),
                  "no_orders": stats.c.last_order_at.is_(None)}
    if activity in conditions:
        query = query.where(conditions[activity])
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.execute(query.order_by(users.c.name, users.c.id)
                      .limit(size).offset((page - 1) * size)).all()
    return {"total": total, "page": page, "size": size, "items": [_customer(r) for r in rows]}


def customer_detail(db, customer_id: int) -> dict | None:
    query, _ = _customer_query()
    row = db.execute(query.where(users.c.id == customer_id)).first()
    if row is None:
        return None
    recent = db.execute(
        select(orders.c.id, orders.c.status, orders.c.total_amount, orders.c.created_at)
        .where(orders.c.user_id == customer_id)
        .order_by(orders.c.created_at.desc()).limit(10)).all()
    return {**_customer(row), "recent_orders": [
        {"id": o.id, "status": o.status, "total": money(o.total_amount),
         "date": to_local_date(o.created_at).isoformat()} for o in recent]}


def recent_orders(db, limit: int = 5) -> list[dict]:
    rows = db.execute(
        select(orders.c.id, users.c.name, orders.c.status, orders.c.total_amount, orders.c.created_at)
        .select_from(orders.join(users))
        .order_by(orders.c.created_at.desc(), orders.c.id.desc()).limit(limit)).all()
    return [{"id": o.id, "customer": o.name, "status": o.status.lower(), "total": money(o.total_amount),
             "date": to_local_date(o.created_at).isoformat()} for o in rows]


def segments(db) -> dict:
    """How many customers are active, inactive or have never ordered."""
    return {k: list_customers(db, "", k, 1, 1)["total"] for k in ("active", "inactive", "no_orders")}


def dashboard(db, days: int) -> dict:
    """Everything the Overview page shows, with the previous period for comparison."""
    end = today_local()
    start = end - timedelta(days=days - 1)
    current = report(db, "daily", start, end)
    previous = report(db, "daily", start - timedelta(days=days), start - timedelta(days=1))
    return {
        "days": days, "from": current["from"], "to": current["to"],
        "overview": overview(db), "current": current["totals"], "previous": previous["totals"],
        "series": current["rows"], "status": order_status(db), "top_products": top_products(db, 5),
        "recent_orders": recent_orders(db), "segments": segments(db),
    }
