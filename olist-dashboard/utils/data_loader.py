
import pandas as pd
from pathlib import Path

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directory
DATA_DIR = BASE_DIR / "data"

def load_datasets():

    datasets = {
        "customers": pd.read_csv(DATA_DIR / "olist_customers_dataset.csv"),
        "orders": pd.read_csv(DATA_DIR / "olist_orders_dataset.csv"),
        "order_items": pd.read_csv(DATA_DIR / "olist_order_items_dataset.csv"),
        "payments": pd.read_csv(DATA_DIR / "olist_order_payments_dataset.csv"),
        "reviews": pd.read_csv(DATA_DIR / "olist_order_reviews_dataset.csv"),
        "products": pd.read_csv(DATA_DIR / "olist_products_dataset.csv"),
        "sellers": pd.read_csv(DATA_DIR / "olist_sellers_dataset.csv"),
        "geolocation": pd.read_csv(DATA_DIR / "olist_geolocation_dataset.csv"),
        "category_translation": pd.read_csv(DATA_DIR / "product_category_name_translation.csv")
    }

    # Convert order date columns
    order_date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for col in order_date_columns:
        datasets["orders"][col] = pd.to_datetime(
            datasets["orders"][col], errors="coerce"
        )

    # Convert review date columns
    review_date_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    for col in review_date_columns:
        datasets["reviews"][col] = pd.to_datetime(
            datasets["reviews"][col], errors="coerce"
        )

    return datasets


