import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str
    jwt_secret: str
    free_delivery_threshold: float
    standard_delivery_charge: float


def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./freshcart.db"),
        jwt_secret=os.getenv(
            "JWT_SECRET",
            "freshcart_dev_secret_change_in_production_at_least_32_bytes",
        ),
        free_delivery_threshold=float(os.getenv("FREE_DELIVERY_THRESHOLD", "25.00")),
        standard_delivery_charge=float(os.getenv("STANDARD_DELIVERY_CHARGE", "4.99")),
    )
