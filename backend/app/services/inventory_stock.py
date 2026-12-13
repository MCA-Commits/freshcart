import os

import httpx
from fastapi import HTTPException


def _fetch_inventory_by_sku() -> dict:
    base_url = os.getenv("INVENTORY_API_URL", "").rstrip("/")
    if not base_url:
        return {}

    inventory_by_sku = {}
    offset = 0

    try:
        with httpx.Client(timeout=5.0) as client:
            while True:
                response = client.get(
                    f"{base_url}/products",
                    params={
                        "limit": 500,
                        "offset": offset,
                        "include_archived": "true",
                    },
                )
                response.raise_for_status()
                page = response.json()

                if not isinstance(page, list):
                    raise HTTPException(
                        status_code=502,
                        detail="Inventory service returned an invalid product list.",
                    )

                for product in page:
                    if (
                        not isinstance(product, dict)
                        or not isinstance(product.get("sku"), str)
                        or not isinstance(product.get("quantity"), int)
                        or not isinstance(product.get("low_stock_threshold"), int)
                        or not isinstance(product.get("is_active"), bool)
                    ):
                        raise HTTPException(
                            status_code=502,
                            detail="Inventory service returned invalid stock details.",
                        )
                    inventory_by_sku[product["sku"].upper()] = product

                if len(page) < 500:
                    break
                offset += len(page)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail="Inventory service returned an unsuccessful response.",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail="Inventory service is unavailable.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail="Inventory service returned invalid JSON.",
        ) from exc

    return inventory_by_sku


def apply_inventory_stock(products: list[dict]) -> list[dict]:
    inventory_by_sku = _fetch_inventory_by_sku()
    enriched_products = []

    for product in products:
        enriched = dict(product)
        sku = enriched.get("sku")
        inventory_product = inventory_by_sku.get(sku.upper()) if sku else None
        if inventory_product:
            enriched["stock"] = inventory_product["quantity"]
            enriched["lowStockThreshold"] = inventory_product["low_stock_threshold"]
            enriched["expiryDate"] = inventory_product.get("expiry_date")
            enriched["isActive"] = inventory_product["is_active"]
        enriched_products.append(enriched)

    return enriched_products
