import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    mongo_uri: str
    jwt_secret: str
    free_delivery_threshold: float
    standard_delivery_charge: float


def get_settings() -> Settings:
    return Settings(
        mongo_uri=os.getenv(
            "MONGO_URI",
            os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017/freshcart"),
        ),
        jwt_secret=os.getenv("JWT_SECRET", "freshcart_dev_secret_change_in_production"),
        free_delivery_threshold=float(os.getenv("FREE_DELIVERY_THRESHOLD", "500")),
        standard_delivery_charge=float(os.getenv("STANDARD_DELIVERY_CHARGE", "40")),
    )
