"""Creates DEMO data in the local development database only."""
import random
from datetime import timedelta

from sqlalchemy import func, insert, select

from .config import DATABASE_URL
from .db import engine
from .service import utc_now
from .tables import metadata, order_items, orders, products, users

NAMES = ["Asha", "Bala", "Charu", "Deepak", "Elango", "Farah", "Gokul", "Harini", "Irfan", "Janani",
         "Karthik", "Lavanya", "Mohan", "Nisha", "Omar", "Priya", "Rahul", "Sneha", "Tarun", "Uma",
         "Varun", "Yamini", "Zara", "Naveen"]
ITEMS = [("Tomatoes 1 kg", 40), ("Onions 1 kg", 35), ("Milk 1 L", 56), ("Brown Bread", 45),
         ("Eggs (12)", 90), ("Basmati Rice 5 kg", 520), ("Bananas (6)", 48), ("Sunflower Oil 1 L", 145)]


def seed():
    if not DATABASE_URL.startswith("sqlite"):
        raise SystemExit("Refusing to seed: demo data is only for a local SQLite database.")
    metadata.create_all(engine)
    rng = random.Random(5)
    now = utc_now()
    with engine.begin() as db:
        if db.scalar(select(func.count()).select_from(users)):
            print("Database already has data; nothing added.")
            return
        db.execute(insert(users), [
            {"id": i, "name": f"{n} (demo)", "email": f"{n.lower()}@example.com", "phone": None,
             "role": "customer", "created_at": now - timedelta(days=rng.randint(1, 300))}
            for i, n in enumerate(NAMES, start=1)])
        db.execute(insert(products), [{"id": i, "name": n} for i, (n, _) in enumerate(ITEMS, start=1)])
        joined = dict(db.execute(select(users.c.id, users.c.created_at)).all())
        order_rows, item_rows = [], []
        for order_id in range(1, 401):
            user_id = rng.randint(1, len(NAMES) - 3)  # last three customers never order
            age = min(rng.random() * 180, (now - joined[user_id]).total_seconds() / 86400)
            total = 0
            for product_id in rng.sample(range(1, len(ITEMS) + 1), rng.randint(1, 4)):
                qty, price = rng.randint(1, 3), ITEMS[product_id - 1][1]
                total += qty * price
                item_rows.append({"order_id": order_id, "product_id": product_id,
                                  "quantity": qty, "unit_price": price})
            status = rng.choices(["delivered", "cancelled"], [92, 8])[0]
            if age < 2 and status != "cancelled":
                status = rng.choice(["placed", "packed", "out_for_delivery"])
            order_rows.append({"id": order_id, "user_id": user_id, "status": status,
                               "total_amount": total, "created_at": now - timedelta(days=age)})
        db.execute(insert(orders), order_rows)
        db.execute(insert(order_items), item_rows)
    print(f"Added {len(NAMES)} demo customers and {len(order_rows)} demo orders.")


if __name__ == "__main__":
    seed()
