
import pandas as pd


def check_duplicates(datasets):

    results = []

    for name, df in datasets.items():

        duplicate_count = df.duplicated().sum()

        results.append({
            "Dataset": name.replace("_", " ").title(),
            "Duplicate Rows": duplicate_count,
            "Duplicate Percentage": round(
                (duplicate_count / len(df)) * 100, 2
            )
        })

    return pd.DataFrame(results)


def clean_datasets(datasets):

    # Remove exact duplicate geolocation records
    datasets["geolocation"] = (
        datasets["geolocation"]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    return datasets



def check_relationships(datasets):

    orders = datasets["orders"]
    customers = datasets["customers"]
    order_items = datasets["order_items"]
    products = datasets["products"]
    sellers = datasets["sellers"]

    results = {
        "Orders without customer": (
            ~orders["customer_id"].isin(customers["customer_id"])
        ).sum(),

        "Order items without order": (
            ~order_items["order_id"].isin(orders["order_id"])
        ).sum(),

        "Order items without product": (
            ~order_items["product_id"].isin(products["product_id"])
        ).sum(),

        "Order items without seller": (
            ~order_items["seller_id"].isin(sellers["seller_id"])
        ).sum()
    }

    return results


def check_key_integrity(datasets):

    checks = {
        "Orders - order_id": datasets["orders"].duplicated(
            subset=["order_id"]
        ).sum(),

        "Customers - customer_id": datasets["customers"].duplicated(
            subset=["customer_id"]
        ).sum(),

        "Products - product_id": datasets["products"].duplicated(
            subset=["product_id"]
        ).sum(),

        "Sellers - seller_id": datasets["sellers"].duplicated(
            subset=["seller_id"]
        ).sum(),

        "Order Items - composite key": datasets["order_items"].duplicated(
            subset=["order_id", "order_item_id"]
        ).sum(),

        "Payments - composite key": datasets["payments"].duplicated(
            subset=["order_id", "payment_sequential"]
        ).sum()
    }

    return checks

