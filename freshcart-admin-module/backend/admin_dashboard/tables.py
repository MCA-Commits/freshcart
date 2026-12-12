"""The shared tables this module READS. Other members own them.

If a teammate uses a different table or column name, change it here (first argument
of Table/Column) and keep the Python key, e.g. Column("full_name", String, key="name").
"""
from sqlalchemy import Column, DateTime, ForeignKey, Integer, MetaData, Numeric, String, Table

metadata = MetaData()

users = Table(  # Member 1
    "users", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(100), nullable=False),
    Column("email", String(150), nullable=False, unique=True),
    Column("phone", String(20)),
    Column("role", String(20), nullable=False, default="customer"),
    Column("created_at", DateTime, nullable=False),
)

products = Table(  # Members 2 and 6
    "products", metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(150), nullable=False),
)

orders = Table(  # Member 4
    "orders", metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id"), nullable=False),
    Column("status", String(30), nullable=False),
    Column("total_amount", Numeric(10, 2), nullable=False),
    Column("created_at", DateTime, nullable=False),
)

order_items = Table(  # Member 4
    "order_items", metadata,
    Column("id", Integer, primary_key=True),
    Column("order_id", Integer, ForeignKey("orders.id"), nullable=False),
    Column("product_id", Integer, ForeignKey("products.id"), nullable=False),
    Column("quantity", Integer, nullable=False),
    Column("unit_price", Numeric(10, 2), nullable=False),
)
