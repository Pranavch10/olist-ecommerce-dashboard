import pandas as pd

def calculate_total_revenue(datasets):
    order_items = datasets["order_items"]
    total_revenue = order_items["price"].sum()
    return round(total_revenue, 2)


def calculate_total_orders(datasets):
    orders = datasets["orders"]
    total_orders = orders["order_id"].nunique()
    return total_orders



def calculate_total_customers(datasets):

    customers = datasets["customers"]

    return customers["customer_unique_id"].nunique()


def calculate_average_order_value(datasets):

    total_revenue = calculate_total_revenue(datasets)
    total_orders = calculate_total_orders(datasets)

    if total_orders == 0:
        return 0

    return round(total_revenue / total_orders, 2)


def calculate_average_delivery_time(datasets):

    orders = datasets["orders"]

    delivered_orders = orders[
        orders["order_status"] == "delivered"
    ].copy()

    valid_orders = delivered_orders.dropna(
        subset=[
            "order_purchase_timestamp",
            "order_delivered_customer_date"
        ]
    )

    delivery_days = (
        valid_orders["order_delivered_customer_date"]
        - valid_orders["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400

    # Exclude impossible negative delivery durations
    delivery_days = delivery_days[delivery_days >= 0]

    if delivery_days.empty:
        return 0

    return round(delivery_days.mean(), 2)



def calculate_monthly_revenue(datasets):

    orders = datasets["orders"]
    order_items = datasets["order_items"]

    # Calculate revenue for each order
    order_revenue = (
        order_items.groupby("order_id")["price"]
        .sum()
        .reset_index()
    )

    # Connect revenue with purchase date
    revenue_data = orders[
        ["order_id", "order_purchase_timestamp"]
    ].merge(
        order_revenue,
        on="order_id",
        how="inner"
    )

    # Group revenue by month
    revenue_data["month"] = (
        revenue_data["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly_revenue = (
        revenue_data.groupby("month")["price"]
        .sum()
        .reset_index()
    )

    monthly_revenue.rename(
        columns={"price": "revenue"},
        inplace=True
    )

    return monthly_revenue


def calculate_monthly_orders(datasets):

    orders = datasets["orders"].copy()

    # Extract month from purchase timestamp
    orders["month"] = (
        orders["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    # Count unique orders per month
    monthly_orders = (
        orders.groupby("month")["order_id"]
        .nunique()
        .reset_index(name="total_orders")
    )

    return monthly_orders



def calculate_order_status(datasets):

    orders = datasets["orders"]

    status_summary = (
        orders["order_status"]
        .value_counts()
        .reset_index()
    )

    status_summary.columns = ["order_status", "total_orders"]

    return status_summary


def calculate_delivery_performance(datasets):

    orders = datasets["orders"]

    # Consider only delivered orders with both dates available
    delivered = orders[
        (orders["order_status"] == "delivered")
    ].dropna(
        subset=[
            "order_delivered_customer_date",
            "order_estimated_delivery_date"
        ]
    ).copy()

    # Calculate delivery delay in days
    delivered["delay_days"] = (
        delivered["order_delivered_customer_date"]
        - delivered["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400

    # Classify deliveries
    delivered["delivery_performance"] = delivered[
        "delay_days"
    ].apply(
        lambda days: "Delayed" if days > 0 else "On Time"
    )

    # Count orders in each category
    performance = (
        delivered["delivery_performance"]
        .value_counts()
        .reindex(["On Time", "Delayed"], fill_value=0)
        .reset_index()
    )

    performance.columns = [
        "Delivery Performance",
        "Total Orders"
    ]

    return performance


def calculate_payment_method_sales(datasets):

    payments = datasets["payments"]

    payment_summary = (
        payments.groupby("payment_type")["payment_value"]
        .sum()
        .reset_index()
        .sort_values("payment_value", ascending=False)
    )

    payment_summary.columns = [
        "Payment Method",
        "Payment Value"
    ]

    return payment_summary


def calculate_monthly_revenue_growth(datasets):

    monthly_revenue = calculate_monthly_revenue(datasets)

    monthly_revenue = monthly_revenue.sort_values("month").copy()

    monthly_revenue["Revenue Growth (%)"] = (
        monthly_revenue["revenue"].pct_change() * 100
    )

    monthly_revenue["Revenue Growth (%)"] = (
        monthly_revenue["Revenue Growth (%)"].round(2)
    )

    return monthly_revenue

def calculate_monthly_aov(datasets):

    orders = datasets["orders"]
    order_items = datasets["order_items"]

    order_revenue = (
        order_items.groupby("order_id")["price"]
        .sum()
        .reset_index()
    )

    order_data = orders[
        ["order_id", "order_purchase_timestamp"]
    ].merge(
        order_revenue,
        on="order_id",
        how="inner"
    )

    order_data["month"] = (
        order_data["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly_aov = (
        order_data.groupby("month")
        .agg(
            revenue=("price", "sum"),
            total_orders=("order_id", "nunique")
        )
        .reset_index()
    )

    monthly_aov["Average Order Value"] = (
        monthly_aov["revenue"] / monthly_aov["total_orders"]
    ).round(2)

    return monthly_aov



def prepare_product_sales(datasets):

    order_items = datasets["order_items"]
    products = datasets["products"]
    translations = datasets["category_translation"]

    product_sales = order_items.merge(
        products[["product_id", "product_category_name"]],
        on="product_id",
        how="left"
    )

    product_sales = product_sales.merge(
        translations[
            ["product_category_name", "product_category_name_english"]
        ],
        on="product_category_name",
        how="left"
    )

    product_sales["Category"] = (
        product_sales["product_category_name_english"]
        .fillna(product_sales["product_category_name"])
        .fillna("Uncategorized")
    )

    return product_sales


def calculate_product_kpis(datasets):

    products = datasets["products"]
    order_items = datasets["order_items"]

    return {
        "total_products": products["product_id"].nunique(),
        "total_categories": products["product_category_name"].nunique(),
        "average_item_price": order_items["price"].mean()
    }


def calculate_category_revenue(datasets):

    product_sales = prepare_product_sales(datasets)

    result = (
        product_sales.groupby("Category")["price"]
        .sum()
        .reset_index()
        .sort_values("price", ascending=False)
        .head(10)
    )

    return result.rename(columns={"price": "Revenue"})


def calculate_category_units_sold(datasets):

    product_sales = prepare_product_sales(datasets)

    result = (
        product_sales.groupby("Category")
        .size()
        .reset_index(name="Units Sold")
        .sort_values("Units Sold", ascending=False)
        .head(10)
    )

    return result


def calculate_category_average_price(datasets):

    product_sales = prepare_product_sales(datasets)

    result = (
        product_sales.groupby("Category")["price"]
        .mean()
        .reset_index()
        .sort_values("price", ascending=False)
        .head(10)
    )

    return result.rename(columns={"price": "Average Item Price"})


def calculate_category_revenue_share(datasets):

    product_sales = prepare_product_sales(datasets)

    revenue = (
        product_sales.groupby("Category")["price"]
        .sum()
        .sort_values(ascending=False)
    )

    top_categories = revenue.head(10)

    other_revenue = revenue.iloc[10:].sum()

    if other_revenue > 0:
        top_categories.loc["Other Categories"] = other_revenue

    result = top_categories.reset_index()

    result.columns = ["Category", "Revenue"]

    result["Revenue Share (%)"] = (
        result["Revenue"] / result["Revenue"].sum() * 100
    ).round(2)

    return result



def prepare_customer_orders(datasets):

    orders = datasets["orders"]
    customers = datasets["customers"]

    customer_orders = orders.merge(
        customers[["customer_id", "customer_unique_id"]],
        on="customer_id",
        how="left"
    )

    customer_orders = customer_orders.dropna(
        subset=["customer_unique_id"]
    )

    return customer_orders


def calculate_customer_kpis(datasets):

    customer_orders = prepare_customer_orders(datasets)

    orders_per_customer = (
        customer_orders.groupby("customer_unique_id")["order_id"]
        .nunique()
    )

    total_customers = orders_per_customer.size

    repeat_customers = (orders_per_customer > 1).sum()

    repeat_rate = (
        repeat_customers / total_customers * 100
        if total_customers > 0 else 0
    )

    return {
        "total_customers": total_customers,
        "repeat_customers": repeat_customers,
        "repeat_rate": repeat_rate
    }


def calculate_monthly_new_customers(datasets):

    customer_orders = prepare_customer_orders(datasets)

    customer_orders = customer_orders.dropna(
        subset=["order_purchase_timestamp"]
    )

    first_purchases = (
        customer_orders.groupby("customer_unique_id")[
            "order_purchase_timestamp"
        ]
        .min()
        .reset_index()
    )

    first_purchases["month"] = (
        first_purchases["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly_customers = (
        first_purchases.groupby("month")
        .size()
        .reset_index(name="New Customers")
        .sort_values("month")
    )

    return monthly_customers


def calculate_customer_type_distribution(datasets):

    customer_orders = prepare_customer_orders(datasets)

    orders_per_customer = (
        customer_orders.groupby("customer_unique_id")["order_id"]
        .nunique()
    )

    customer_types = orders_per_customer.apply(
        lambda x: "Repeat Customers" if x > 1
        else "One-Time Customers"
    )

    result = (
        customer_types.value_counts()
        .reindex(
            ["One-Time Customers", "Repeat Customers"],
            fill_value=0
        )
        .reset_index()
    )

    result.columns = ["Customer Type", "Number of Customers"]

    return result


def calculate_purchase_frequency(datasets):

    customer_orders = prepare_customer_orders(datasets)

    orders_per_customer = (
        customer_orders.groupby("customer_unique_id")["order_id"]
        .nunique()
    )

    frequency = orders_per_customer.apply(
        lambda x: "4+ Orders" if x >= 4
        else f"{x} Order" if x == 1
        else f"{x} Orders"
    )

    category_order = [
        "1 Order",
        "2 Orders",
        "3 Orders",
        "4+ Orders"
    ]

    result = (
        frequency.value_counts()
        .reindex(category_order, fill_value=0)
        .rename_axis("Purchase Frequency")
        .reset_index(name="Number of Customers")
    )

    return result


def calculate_review_distribution(datasets):

    reviews = datasets["reviews"]

    result = (
        reviews.dropna(subset=["review_score"])
        .groupby("review_score")
        .size()
        .reset_index(name="Number of Reviews")
        .sort_values("review_score")
    )

    return result


def prepare_delivered_orders(datasets):
    orders = datasets["orders"].copy()

    delivered = orders[
        orders["order_status"] == "delivered"
    ].copy()

    delivered = delivered.dropna(
        subset=[
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date"
        ]
    )

    delivered["delivery_time_days"] = (
        delivered["order_delivered_customer_date"]
        - delivered["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400

    delivered["delay_days"] = (
        delivered["order_delivered_customer_date"]
        - delivered["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400

    # Exclude invalid negative delivery durations
    delivered = delivered[
        delivered["delivery_time_days"] >= 0
    ].copy()

    return delivered


def calculate_delivery_kpis(datasets):
    delivered = prepare_delivered_orders(datasets)

    if delivered.empty:
        return {
            "average_delivery_days": 0,
            "on_time_rate": 0,
            "average_delay_days": 0
        }

    on_time_orders = (delivered["delay_days"] <= 0).sum()
    total_orders = len(delivered)

    delayed_orders = delivered[
        delivered["delay_days"] > 0
    ]

    average_delay = (
        delayed_orders["delay_days"].mean()
        if not delayed_orders.empty else 0
    )

    return {
        "average_delivery_days": delivered[
            "delivery_time_days"
        ].mean(),
        "on_time_rate": (on_time_orders / total_orders) * 100,
        "average_delay_days": average_delay
    }


def calculate_monthly_delivery_time(datasets):
    delivered = prepare_delivered_orders(datasets)

    delivered["month"] = (
        delivered["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly_delivery = (
        delivered.groupby("month")["delivery_time_days"]
        .mean()
        .reset_index(name="Average Delivery Time")
        .sort_values("month")
    )

    return monthly_delivery


def calculate_delivery_delay_distribution(datasets):
    delivered = prepare_delivered_orders(datasets)

    delayed = delivered[
        delivered["delay_days"] > 0
    ].copy()

    categories = ["1–3 Days Late", "4–7 Days Late", "8+ Days Late"]

    if delayed.empty:
        return pd.DataFrame({
            "Delay Category": categories,
            "Number of Orders": [0, 0, 0]
        })

    delayed["Delay Category"] = pd.cut(
        delayed["delay_days"],
        bins=[0, 3, 7, float("inf")],
        labels=categories,
        include_lowest=False
    )

    result = (
        delayed["Delay Category"]
        .value_counts()
        .reindex(categories, fill_value=0)
        .rename_axis("Delay Category")
        .reset_index(name="Number of Orders")
    )

    return result


def calculate_state_metrics(datasets):

    orders = datasets["orders"].copy()
    customers = datasets["customers"].copy()
    order_items = datasets["order_items"].copy()

    # Calculate revenue for each order
    order_revenue = (
        order_items.groupby("order_id")["price"]
        .sum()
        .reset_index(name="Revenue")
    )

    # Attach revenue and customer information to orders
    state_data = orders.merge(
        order_revenue,
        on="order_id",
        how="left"
    )

    state_data = state_data.merge(
        customers[
            ["customer_id", "customer_unique_id", "customer_state"]
        ],
        on="customer_id",
        how="left"
    )

    state_data = state_data.dropna(subset=["customer_state"])

    # Aggregate business metrics by state
    state_metrics = (
        state_data.groupby("customer_state")
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("order_id", "nunique"),
            Customers=("customer_unique_id", "nunique")
        )
        .reset_index()
    )

    state_metrics["Average Order Value"] = (
        state_metrics["Revenue"] / state_metrics["Orders"]
    )

    state_metrics = state_metrics.rename(
        columns={"customer_state": "State"}
    )

    state_metrics = state_metrics.sort_values(
        "Revenue",
        ascending=False
    )

    return state_metrics


def calculate_geographic_kpis(datasets):

    state_metrics = calculate_state_metrics(datasets)

    if state_metrics.empty:
        return {
            "total_states": 0,
            "top_revenue_state": "N/A",
            "top_order_state": "N/A"
        }

    top_revenue_state = state_metrics.loc[
        state_metrics["Revenue"].idxmax(), "State"
    ]

    top_order_state = state_metrics.loc[
        state_metrics["Orders"].idxmax(), "State"
    ]

    return {
        "total_states": state_metrics["State"].nunique(),
        "top_revenue_state": top_revenue_state,
        "top_order_state": top_order_state
    }


def calculate_rfm_segments(datasets):

    orders = datasets["orders"].copy()
    customers = datasets["customers"].copy()
    order_items = datasets["order_items"].copy()

    # Connect orders with unique customers
    customer_orders = orders.merge(
        customers[["customer_id", "customer_unique_id"]],
        on="customer_id",
        how="left"
    )

    # Calculate order-level monetary value
    order_revenue = (
        order_items.groupby("order_id")["price"]
        .sum()
        .reset_index(name="Revenue")
    )

    customer_orders = customer_orders.merge(
        order_revenue,
        on="order_id",
        how="left"
    )

    customer_orders = customer_orders.dropna(
        subset=[
            "customer_unique_id",
            "order_purchase_timestamp"
        ]
    )

    # Use the day after the latest purchase as the reference date
    reference_date = (
        customer_orders["order_purchase_timestamp"].max()
        + pd.Timedelta(days=1)
    )

    # Calculate RFM metrics
    rfm = (
        customer_orders.groupby("customer_unique_id")
        .agg(
            Recency=(
                "order_purchase_timestamp",
                lambda x: (reference_date - x.max()).days
            ),
            Frequency=("order_id", "nunique"),
            Monetary=("Revenue", "sum")
        )
        .reset_index()
    )

    # Score customers from 1 to 4
    # Higher recency score means a more recent purchase
    rfm["R_Score"] = pd.qcut(
        rfm["Recency"].rank(method="first"),
        4,
        labels=[4, 3, 2, 1]
    ).astype(int)

    rfm["F_Score"] = pd.qcut(
        rfm["Frequency"].rank(method="first"),
        4,
        labels=[1, 2, 3, 4]
    ).astype(int)

    rfm["M_Score"] = pd.qcut(
        rfm["Monetary"].rank(method="first"),
        4,
        labels=[1, 2, 3, 4]
    ).astype(int)

    # Assign interpretable customer segments
    def assign_segment(row):

        if row["R_Score"] >= 3 and row["F_Score"] >= 3:
            return "Loyal Customers"

        elif row["R_Score"] >= 3 and row["F_Score"] <= 2:
            return "Recent Customers"

        elif row["R_Score"] <= 2 and row["F_Score"] >= 3:
            return "At Risk"

        elif row["R_Score"] <= 2 and row["F_Score"] <= 2:
            return "Inactive Customers"

        return "Other Customers"

    rfm["Customer Segment"] = rfm.apply(
        assign_segment,
        axis=1
    )

    return rfm


def calculate_rfm_summary(datasets):

    rfm = calculate_rfm_segments(datasets)

    summary = (
    rfm.groupby("Customer Segment")
    .agg(
        Customers=("customer_unique_id", "count"),
        **{
            "Average Revenue": ("Monetary", "mean"),
            "Average Frequency": ("Frequency", "mean"),
            "Average Recency": ("Recency", "mean")
        }
    )
    .reset_index()
    )
    return summary





