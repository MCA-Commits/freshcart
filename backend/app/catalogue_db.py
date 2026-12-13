from pymongo.collection import Collection
from .database import get_database


def get_products_collection() -> Collection:
    return get_database()["catalogue_products"]
