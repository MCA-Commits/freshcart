import os
from functools import lru_cache

from fastapi import HTTPException
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.errors import PyMongoError


@lru_cache(maxsize=1)
def _create_products_collection() -> Collection:
    client = MongoClient(
        os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017/freshcart"),
        serverSelectionTimeoutMS=5000,
    )
    try:
        collection_name = os.getenv("MONGODB_COLLECTION", "catalogue_products")
        collection = client[os.getenv("MONGODB_DATABASE", "freshcart")][collection_name]
        collection.create_index("sku", unique=True, sparse=True)
        collection.create_index([("productName", "text"), ("category", "text")])
        return collection
    except PyMongoError:
        client.close()
        raise


def get_products_collection() -> Collection:
    try:
        return _create_products_collection()
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Product database is unavailable. Check the MongoDB connection.",
        ) from exc
