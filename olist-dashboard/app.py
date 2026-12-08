
import streamlit as st
import pandas as pd
import calendar
import plotly.graph_objects as go
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.data_loader import load_datasets
from utils.data_summary import get_dataset_overview
from utils.data_quality import check_duplicates
from utils.data_quality import clean_datasets, check_relationships,check_key_integrity
from utils.business_metrics import (
    calculate_total_revenue,
    calculate_total_orders,
    calculate_total_customers,
    calculate_average_order_value,
    calculate_average_delivery_time,
    calculate_monthly_revenue,
    calculate_monthly_orders,
    calculate_order_status,
    calculate_delivery_performance,
    calculate_payment_method_sales,
    calculate_monthly_revenue_growth,
    calculate_monthly_revenue_growth,
    calculate_monthly_aov,
    prepare_product_sales,
    calculate_product_kpis,
    calculate_category_revenue,
    calculate_category_units_sold,
    calculate_category_average_price,
    calculate_category_revenue_share,
    calculate_customer_kpis,
    calculate_monthly_new_customers,
    calculate_customer_type_distribution,
    calculate_purchase_frequency,
    calculate_review_distribution,
    prepare_delivered_orders,
    calculate_delivery_kpis,
    calculate_monthly_delivery_time,
    calculate_delivery_delay_distribution,
    calculate_state_metrics,
    calculate_geographic_kpis,
    calculate_rfm_summary,
    calculate_rfm_segments
)


st.set_page_config(
    page_title="Olist Business Analytics",
    page_icon="📊",
    layout="wide"
)

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Executive Overview",
        "Sales Analysis",
        "Product Analysis",
        "Customer Analysis",
        "Delivery Analysis",
        "Geographic Analysis"
    ]
)

datasets = load_datasets()
datasets = clean_datasets(datasets)

# st.success("All datasets loaded successfully!")
# st.write("Number of datasets:", len(datasets))
# relationship_results = check_relationships(datasets)

# print(relationship_results)
# key_results = check_key_integrity(datasets)
# st.subheader("Key Integrity Validation")
# print(key_results)


total_revenue = calculate_total_revenue(datasets)
total_orders = calculate_total_orders(datasets)
total_customers = calculate_total_customers(datasets)
average_order_value = calculate_average_order_value(datasets)
average_delivery_time = calculate_average_delivery_time(datasets)
monthly_revenue = calculate_monthly_revenue(datasets)
monthly_orders = calculate_monthly_orders(datasets)
order_status = calculate_order_status(datasets)
delivery_performance = calculate_delivery_performance(datasets)


if page == "Executive Overview":

    st.title("Olist E-Commerce Business Analytics")
    st.subheader("Executive Overview")
    st.write(
        "Monitor overall business performance, revenue trends "
        "and delivery efficiency."
    )

    # =====================================
    # KPI CARDS
    # =====================================

    total_revenue = calculate_total_revenue(datasets)
    total_orders = calculate_total_orders(datasets)
    total_customers = calculate_total_customers(datasets)
    average_order_value = calculate_average_order_value(datasets)
    average_delivery_time = calculate_average_delivery_time(datasets)

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Revenue",
        f"R$ {total_revenue:,.0f}"
    )

    col2.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    col3.metric(
        "Unique Customers",
        f"{total_customers:,}"
    )

    col4.metric(
        "Average Order Value",
        f"R$ {average_order_value:,.2f}"
    )

    col5.metric(
        "Avg. Delivery Time",
        f"{average_delivery_time:.1f} days"
    )

    st.divider()

    # =====================================
    # PREPARE MONTHLY BUSINESS DATA
    # =====================================

    orders = datasets["orders"].copy()
    order_items = datasets["order_items"].copy()

    # Revenue per order
    order_revenue = (
        order_items.groupby("order_id")["price"]
        .sum()
        .reset_index(name="Revenue")
    )

    # Attach purchase dates
    monthly_data = orders[
        ["order_id", "order_purchase_timestamp"]
    ].merge(
        order_revenue,
        on="order_id",
        how="left"
    )

    monthly_data = monthly_data.dropna(
        subset=["order_purchase_timestamp"]
    )

    monthly_data["month"] = (
        monthly_data["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    # Aggregate revenue and orders
    monthly_summary = (
        monthly_data.groupby("month")
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("order_id", "nunique")
        )
        .reset_index()
        .sort_values("month")
    )

    monthly_summary["Revenue Moving Average"] = (
        monthly_summary["Revenue"]
        .rolling(window=3, min_periods=1)
        .mean()
    )

    # =====================================
    # CHART 1: REVENUE + ORDER TREND
    # =====================================

    st.subheader("Revenue and Order Performance")

    fig_revenue = make_subplots(specs=[[{"secondary_y": True}]])

    fig_revenue.add_trace(
        go.Bar(
            x=monthly_summary["month"],
            y=monthly_summary["Revenue"],
            name="Monthly Revenue",
            opacity=0.55,
            marker_color="#4C78A8"
        ),
        secondary_y=False
    )

    fig_revenue.add_trace(
        go.Scatter(
            x=monthly_summary["month"],
            y=monthly_summary["Revenue Moving Average"],
            name="3-Month Revenue Average",
            mode="lines",
            line=dict(color="#F58518", width=3)
        ),
        secondary_y=False
    )

    fig_revenue.add_trace(
        go.Scatter(
            x=monthly_summary["month"],
            y=monthly_summary["Orders"],
            name="Number of Orders",
            mode="lines+markers",
            line=dict(color="#54A24B", width=2),
            marker=dict(size=7)
        ),
        secondary_y=True
    )

    fig_revenue.update_layout(
        template="plotly_white",
        height=460,
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        margin=dict(l=20, r=20, t=50, b=20)
    )

    fig_revenue.update_xaxes(
        title_text="Purchase Month",
        tickformat="%b %Y"
    )

    fig_revenue.update_yaxes(
        title_text="Revenue (BRL)",
        secondary_y=False
    )

    fig_revenue.update_yaxes(
        title_text="Number of Orders",
        secondary_y=True
    )

    st.plotly_chart(
        fig_revenue,
        use_container_width=True
    )

    st.caption(
        "Bars represent monthly product revenue, the orange line represents "
        "the three-month moving average, and the green line represents order volume."
    )

    st.divider()

    # =====================================
    # CHART 2: DELIVERY PERFORMANCE
    # =====================================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Delivery Performance Breakdown")

        delivery_performance = calculate_delivery_performance(datasets)

        fig_delivery = px.pie(
            delivery_performance,
            names="Delivery Performance",
            values="Total Orders",
            hole=0.62,
            color="Delivery Performance",
            color_discrete_map={
                "On Time": "#2CA02C",
                "Delayed": "#E45756"
            }
        )

        fig_delivery.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Orders: %{value:,}<br>"
                "Share: %{percent}<extra></extra>"
            )
        )

        fig_delivery.update_layout(
            template="plotly_white",
            height=370,
            showlegend=False,
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.plotly_chart(
            fig_delivery,
            use_container_width=True
        )

    # =====================================
    # CHART 3: MONTHLY DELIVERY TREND
    # =====================================

    with col2:

        st.subheader("Monthly Average Delivery Time")

        delivered_orders = orders[
            orders["order_status"] == "delivered"
        ].copy()

        delivered_orders = delivered_orders.dropna(
            subset=[
                "order_purchase_timestamp",
                "order_delivered_customer_date"
            ]
        )

        delivered_orders["delivery_days"] = (
            delivered_orders["order_delivered_customer_date"]
            - delivered_orders["order_purchase_timestamp"]
        ).dt.total_seconds() / 86400

        delivered_orders = delivered_orders[
            delivered_orders["delivery_days"] >= 0
        ].copy()

        delivered_orders["month"] = (
            delivered_orders["order_purchase_timestamp"]
            .dt.to_period("M")
            .dt.to_timestamp()
        )

        monthly_delivery = (
            delivered_orders.groupby("month")["delivery_days"]
            .mean()
            .reset_index(name="Average Delivery Days")
            .sort_values("month")
        )

        fig_monthly_delivery = px.line(
            monthly_delivery,
            x="month",
            y="Average Delivery Days",
            markers=True,
            line_shape="spline"
        )

        fig_monthly_delivery.update_traces(
            line=dict(color="#E45756", width=3),
            marker=dict(size=7),
            hovertemplate=(
                "<b>%{x|%b %Y}</b><br>"
                "Average delivery: %{y:.2f} days"
                "<extra></extra>"
            )
        )

        fig_monthly_delivery.update_layout(
            template="plotly_white",
            height=370,
            hovermode="x unified",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis_title="Purchase Month",
            yaxis_title="Average Delivery Time (Days)"
        )

        fig_monthly_delivery.update_xaxes(
            tickformat="%b %Y"
        )

        st.plotly_chart(
            fig_monthly_delivery,
            use_container_width=True
        )

    st.caption(
        "Delivery metrics use delivered orders with valid purchase and actual delivery timestamps."
    )



elif page == "Sales Analysis":

    st.title("Sales Analysis")
    st.write(
        "Explore revenue performance, payment behaviour, "
        "average order value and sales seasonality."
    )

    orders = datasets["orders"].copy()
    order_items = datasets["order_items"].copy()
    payments = datasets["payments"].copy()

    # =====================================
    # PREPARE SALES DATA
    # =====================================

    order_revenue = (
        order_items.groupby("order_id")["price"]
        .sum()
        .reset_index(name="Revenue")
    )

    sales_data = orders[
        ["order_id", "order_purchase_timestamp"]
    ].merge(
        order_revenue,
        on="order_id",
        how="inner"
    )

    sales_data = sales_data.dropna(
        subset=["order_purchase_timestamp"]
    )

    sales_data["month"] = (
        sales_data["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    sales_data["year"] = sales_data["month"].dt.year
    sales_data["month_number"] = sales_data["month"].dt.month
    sales_data["month_name"] = sales_data["month_number"].apply(
        lambda x: calendar.month_abbr[x]
    )

    sales_data["weekday"] = (
        sales_data["order_purchase_timestamp"].dt.day_name()
    )

    # =====================================
    # KPI CARDS
    # =====================================

    total_revenue = sales_data["Revenue"].sum()
    total_orders = sales_data["order_id"].nunique()
    average_order_value = total_revenue / total_orders if total_orders else 0

    payment_value = payments["payment_value"].sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Product Revenue",
        f"R$ {total_revenue:,.0f}"
    )

    col2.metric(
        "Orders",
        f"{total_orders:,}"
    )

    col3.metric(
        "Average Order Value",
        f"R$ {average_order_value:,.2f}"
    )

    col4.metric(
        "Total Payment Value",
        f"R$ {payment_value:,.0f}"
    )

    st.divider()

    # =====================================
    # CHART 1: MONTHLY REVENUE + GROWTH
    # =====================================

    st.subheader("Monthly Revenue Performance")

    monthly_sales = (
        sales_data.groupby("month")
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("order_id", "nunique")
        )
        .reset_index()
        .sort_values("month")
    )

    monthly_sales["Growth (%)"] = (
        monthly_sales["Revenue"].pct_change() * 100
    )

    fig_revenue = go.Figure()

    fig_revenue.add_trace(
        go.Bar(
            x=monthly_sales["month"],
            y=monthly_sales["Revenue"],
            name="Revenue",
            marker_color="#4C78A8",
            yaxis="y"
        )
    )

    fig_revenue.add_trace(
        go.Scatter(
            x=monthly_sales["month"],
            y=monthly_sales["Growth (%)"],
            name="Revenue Growth",
            mode="lines+markers",
            line=dict(color="#F58518", width=3),
            yaxis="y2"
        )
    )

    fig_revenue.update_layout(
        template="plotly_white",
        height=440,
        hovermode="x unified",
        legend=dict(
            orientation="h",
            y=1.12,
            x=1,
            xanchor="right"
        ),
        yaxis=dict(title="Revenue (BRL)"),
        yaxis2=dict(
            title="Revenue Growth (%)",
            overlaying="y",
            side="right",
            showgrid=False
        ),
        xaxis=dict(
            title="Month",
            tickformat="%b %Y"
        ),
        margin=dict(l=20, r=20, t=60, b=20)
    )

    st.plotly_chart(
        fig_revenue,
        use_container_width=True
    )

    st.caption(
        "Revenue is calculated using order item prices, excluding freight. "
        "Growth represents percentage change compared with the previous month."
    )

    st.divider()

    # =====================================
    # CHART 2: PAYMENT METHOD DISTRIBUTION
    # =====================================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Payment Value by Method")

        payment_summary = (
            payments.groupby("payment_type")["payment_value"]
            .sum()
            .reset_index()
            .sort_values("payment_value", ascending=False)
        )

        payment_summary["Payment Method"] = (
            payment_summary["payment_type"]
            .str.replace("_", " ")
            .str.title()
        )

        fig_payment = px.pie(
            payment_summary,
            names="Payment Method",
            values="payment_value",
            hole=0.60
        )

        fig_payment.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Payment Value: R$ %{value:,.2f}<br>"
                "Share: %{percent}<extra></extra>"
            )
        )

        fig_payment.update_layout(
            template="plotly_white",
            height=390,
            showlegend=False,
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.plotly_chart(
            fig_payment,
            use_container_width=True
        )

    # =====================================
    # CHART 3: MONTHLY AOV
    # =====================================

    with col2:

        st.subheader("Monthly Average Order Value")

        monthly_aov = (
            sales_data.groupby("month")
            .agg(
                Revenue=("Revenue", "sum"),
                Orders=("order_id", "nunique")
            )
            .reset_index()
        )

        monthly_aov["Average Order Value"] = (
            monthly_aov["Revenue"] / monthly_aov["Orders"]
        )

        fig_aov = px.area(
            monthly_aov,
            x="month",
            y="Average Order Value",
            markers=True
        )

        fig_aov.update_traces(
            line=dict(color="#54A24B", width=3),
            fillcolor="rgba(84,162,75,0.15)",
            hovertemplate=(
                "<b>%{x|%b %Y}</b><br>"
                "Average Order Value: R$ %{y:,.2f}"
                "<extra></extra>"
            )
        )

        fig_aov.update_layout(
            template="plotly_white",
            height=390,
            hovermode="x unified",
            xaxis_title="Month",
            yaxis_title="Average Order Value (BRL)",
            margin=dict(l=20, r=20, t=30, b=20)
        )

        fig_aov.update_xaxes(tickformat="%b %Y")

        st.plotly_chart(
            fig_aov,
            use_container_width=True
        )

    st.divider()

    # =====================================
    # CHART 4: SALES SEASONALITY HEATMAP
    # =====================================

    st.subheader("Sales Seasonality: Month vs Day of Week")

    seasonality = (
        sales_data.groupby(["month_name", "weekday"])["Revenue"]
        .sum()
        .reset_index()
    )

    month_order = list(calendar.month_abbr)[1:]
    weekday_order = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    heatmap_data = seasonality.pivot(
        index="month_name",
        columns="weekday",
        values="Revenue"
    ).reindex(
        index=month_order,
        columns=weekday_order
    ).fillna(0)

    fig_heatmap = px.imshow(
        heatmap_data,
        labels={
            "x": "Day of Week",
            "y": "Month",
            "color": "Revenue (BRL)"
        },
        x=weekday_order,
        y=month_order,
        color_continuous_scale="Blues",
        aspect="auto"
    )

    fig_heatmap.update_layout(
        template="plotly_white",
        height=480,
        margin=dict(l=20, r=20, t=30, b=20)
    )

    st.plotly_chart(
        fig_heatmap,
        use_container_width=True
    )

    st.caption(
        "The heatmap aggregates product revenue by purchase month "
        "and day of the week. It shows historical sales patterns, "
        "not a forecast."
    )



elif page == "Product Analysis":

    st.title("Product Analysis")

    st.write(
        "Analyze product category performance, sales volume, "
        "pricing and revenue contribution."
    )

    # Calculate KPIs
    product_kpis = calculate_product_kpis(datasets)

    # KPI cards
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Products",
        f'{product_kpis["total_products"]:,}'
    )

    col2.metric(
        "Product Categories",
        f'{product_kpis["total_categories"]:,}'
    )

    col3.metric(
        "Average Item Selling Price",
        f'R$ {product_kpis["average_item_price"]:,.2f}'
    )

    st.divider()

    # Prepare all chart data
    category_revenue = calculate_category_revenue(datasets)
    category_units = calculate_category_units_sold(datasets)
    category_prices = calculate_category_average_price(datasets)
    revenue_share = calculate_category_revenue_share(datasets)

    # First row
    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top 10 Categories by Revenue")

        st.bar_chart(
            category_revenue,
            x="Category",
            y="Revenue",
            horizontal=True,
            x_label="Product Category",
            y_label="Revenue (BRL)"
        )

    with col2:

        st.subheader("Top 10 Categories by Units Sold")

        st.bar_chart(
            category_units,
            x="Category",
            y="Units Sold",
            horizontal=True,
            x_label="Product Category",
            y_label="Units Sold"
        )

    st.divider()

    # Second row
    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Average Item Price by Category")

        st.bar_chart(
            category_prices,
            x="Category",
            y="Average Item Price",
            horizontal=True,
            x_label="Product Category",
            y_label="Average Price (BRL)"
        )

    with col2:

        st.subheader("Category Revenue Contribution")

        st.bar_chart(
            revenue_share,
            x="Category",
            y="Revenue Share (%)",
            horizontal=True,
            x_label="Product Category",
            y_label="Revenue Share (%)"
        )

    st.caption(
        "Revenue is calculated using product prices and excludes freight. "
        "These preliminary calculations include all order-item records, "
        "consistent with the current revenue calculation."
    )



elif page == "Customer Analysis":

    st.title("Customer Analysis")
    st.write(
        "Understand customer acquisition, purchasing behaviour, "
        "retention and customer satisfaction."
    )

    # =====================================
    # KPI CARDS
    # =====================================

    customer_kpis = calculate_customer_kpis(datasets)

    rfm = calculate_rfm_segments(datasets)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Unique Customers",
        f'{customer_kpis["total_customers"]:,}'
    )

    col2.metric(
        "Repeat Customers",
        f'{customer_kpis["repeat_customers"]:,}'
    )

    col3.metric(
        "Repeat Purchase Rate",
        f'{customer_kpis["repeat_rate"]:.2f}%'
    )

    col4.metric(
        "Customer Segments",
        f'{rfm["Customer Segment"].nunique()}'
    )

    st.divider()

    # =====================================
    # CHART 1: CUSTOMER SEGMENTATION
    # =====================================

    st.subheader("Customer Segmentation")

    segment_summary = calculate_rfm_summary(datasets)

    fig_segments = px.treemap(
        segment_summary,
        path=["Customer Segment"],
        values="Customers",
        color="Average Revenue",
        color_continuous_scale="Blues",
        hover_data={
            "Average Revenue": ":.2f",
            "Average Frequency": ":.2f",
            "Average Recency": ":.1f"
        }
    )

    fig_segments.update_layout(
        template="plotly_white",
        height=430,
        margin=dict(l=20, r=20, t=30, b=20)
    )

    st.plotly_chart(
        fig_segments,
        use_container_width=True
    )

    st.caption(
        "Customer segments are derived from Recency, Frequency and Monetary "
        "scores. These are historical segments based on the dataset period."
    )

    st.divider()

    # =====================================
    # CHART 2: PURCHASE FREQUENCY
    # =====================================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Customer Purchase Frequency")

        purchase_frequency = calculate_purchase_frequency(datasets)

        fig_frequency = px.bar(
            purchase_frequency,
            x="Purchase Frequency",
            y="Number of Customers",
            color="Number of Customers",
            color_continuous_scale="Blues",
            text="Number of Customers"
        )

        fig_frequency.update_traces(
            textposition="outside"
        )

        fig_frequency.update_layout(
            template="plotly_white",
            height=390,
            showlegend=False,
            coloraxis_showscale=False,
            xaxis_title="Number of Orders",
            yaxis_title="Number of Customers",
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.plotly_chart(
            fig_frequency,
            use_container_width=True
        )

    # =====================================
    # CHART 3: CUSTOMER ACQUISITION
    # =====================================

    with col2:

        st.subheader("Monthly Customer Acquisition")

        monthly_customers = calculate_monthly_new_customers(datasets)

        fig_acquisition = px.area(
            monthly_customers,
            x="month",
            y="New Customers",
            markers=True
        )

        fig_acquisition.update_traces(
            line=dict(color="#4C78A8", width=3),
            fillcolor="rgba(76,120,168,0.15)",
            hovertemplate=(
                "<b>%{x|%b %Y}</b><br>"
                "New Customers: %{y:,}<extra></extra>"
            )
        )

        fig_acquisition.update_layout(
            template="plotly_white",
            height=390,
            hovermode="x unified",
            xaxis_title="Purchase Month",
            yaxis_title="New Customers",
            margin=dict(l=20, r=20, t=30, b=20)
        )

        fig_acquisition.update_xaxes(
            tickformat="%b %Y"
        )

        st.plotly_chart(
            fig_acquisition,
            use_container_width=True
        )

    st.divider()

    # =====================================
    # CHART 4: REVIEW SCORE DISTRIBUTION
    # =====================================

    st.subheader("Customer Satisfaction Analysis")

    reviews = datasets["reviews"].dropna(
        subset=["review_score"]
    ).copy()

    review_summary = (
        reviews.groupby("review_score")
        .size()
        .reset_index(name="Number of Reviews")
    )

    fig_reviews = px.bar(
        review_summary,
        x="review_score",
        y="Number of Reviews",
        color="review_score",
        color_continuous_scale="RdYlGn",
        text="Number of Reviews"
    )

    fig_reviews.update_traces(
        textposition="outside"
    )

    fig_reviews.update_layout(
        template="plotly_white",
        height=400,
        coloraxis_showscale=False,
        xaxis=dict(
            title="Review Score",
            tickmode="array",
            tickvals=[1, 2, 3, 4, 5]
        ),
        yaxis_title="Number of Reviews",
        margin=dict(l=20, r=20, t=30, b=20)
    )

    st.plotly_chart(
        fig_reviews,
        use_container_width=True
    )

    st.caption(
        "New customers are identified by their first recorded purchase "
        "within the dataset. RFM revenue uses product prices excluding freight."
    )


elif page == "Delivery Analysis":

    st.title("Delivery Analysis")
    st.write(
        "Evaluate delivery speed, on-time performance and order delays."
    )

    # -------------------------
    # KPI CARDS
    # -------------------------

    delivery_kpis = calculate_delivery_kpis(datasets)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Delivery Time",
        f'{delivery_kpis["average_delivery_days"]:.2f} days'
    )

    col2.metric(
        "On-Time Delivery Rate",
        f'{delivery_kpis["on_time_rate"]:.2f}%'
    )

    col3.metric(
        "Average Delay (Delayed Orders)",
        f'{delivery_kpis["average_delay_days"]:.2f} days'
    )

    st.divider()

    # -------------------------
    # CHART DATA
    # -------------------------

    monthly_delivery = calculate_monthly_delivery_time(datasets)

    delivery_performance = calculate_delivery_performance(datasets)

    delay_distribution = calculate_delivery_delay_distribution(datasets)

    # -------------------------
    # CHART 1: MONTHLY DELIVERY TIME
    # -------------------------

    st.subheader("Monthly Average Delivery Time")

    st.line_chart(
        monthly_delivery,
        x="month",
        y="Average Delivery Time",
        x_label="Month",
        y_label="Average Delivery Time (Days)"
    )

    st.divider()

    # -------------------------
    # CHART 2: ON-TIME VS DELAYED
    # -------------------------

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("On-Time vs Delayed Deliveries")

        st.bar_chart(
            delivery_performance,
            x="Delivery Performance",
            y="Total Orders",
            x_label="Delivery Performance",
            y_label="Number of Orders"
        )

    # -------------------------
    # CHART 3: DELAY DISTRIBUTION
    # -------------------------

    with col2:
        st.subheader("Distribution of Delivery Delays")

        st.bar_chart(
        delivery_performance,
        x="Delivery Performance",
        y="Total Orders",
        x_label="Delivery Performance",
        y_label="Number of Orders"
    )

    st.caption(
        "Delivery time is measured from purchase to customer delivery. "
        "On-time performance compares the actual delivery date with the "
        "estimated delivery date. Orders with missing required dates are excluded."
    )


elif page == "Geographic Analysis":

    st.title("Geographic Analysis")
    st.write(
        "Explore revenue, order volume and customer distribution "
        "across Brazilian states."
    )

    # -------------------------
    # KPI CARDS
    # -------------------------

    geographic_kpis = calculate_geographic_kpis(datasets)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "States Covered",
        geographic_kpis["total_states"]
    )

    col2.metric(
        "Top State by Revenue",
        geographic_kpis["top_revenue_state"]
    )

    col3.metric(
        "Top State by Orders",
        geographic_kpis["top_order_state"]
    )

    st.divider()

    # -------------------------
    # PREPARE STATE DATA
    # -------------------------

    state_metrics = calculate_state_metrics(datasets)

    # -------------------------
    # CHART 1: REVENUE BY STATE
    # -------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top 10 States by Revenue")

        revenue_by_state = (
            state_metrics.nlargest(10, "Revenue")
            .sort_values("Revenue", ascending=True)
        )

        st.bar_chart(
            revenue_by_state,
            x="State",
            y="Revenue",
            x_label="Brazilian State",
            y_label="Revenue (BRL)",
            horizontal=True
        )

    # -------------------------
    # CHART 2: ORDERS BY STATE
    # -------------------------

    with col2:

        st.subheader("Top 10 States by Orders")

        orders_by_state = (
            state_metrics.nlargest(10, "Orders")
            .sort_values("Orders", ascending=True)
        )

        st.bar_chart(
            orders_by_state,
            x="State",
            y="Orders",
            x_label="Brazilian State",
            y_label="Number of Orders",
            horizontal=True
        )

    st.divider()

    # -------------------------
    # CHART 3: CUSTOMERS BY STATE
    # -------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top 10 States by Customers")

        customers_by_state = (
            state_metrics.nlargest(10, "Customers")
            .sort_values("Customers", ascending=True)
        )

        st.bar_chart(
            customers_by_state,
            x="State",
            y="Customers",
            x_label="Brazilian State",
            y_label="Unique Customers",
            horizontal=True
        )

    # -------------------------
    # CHART 4: AVERAGE ORDER VALUE
    # -------------------------

    with col2:

        st.subheader("Average Order Value by State")

        aov_by_state = (
            state_metrics.nlargest(10, "Revenue")
            .sort_values("Average Order Value", ascending=True)
        )

        st.bar_chart(
            aov_by_state,
            x="State",
            y="Average Order Value",
            x_label="Brazilian State",
            y_label="Average Order Value (BRL)",
            horizontal=True
        )

    st.caption(
        "Revenue is calculated using product prices and excludes freight. "
        "Customer counts use unique customer IDs. The analysis includes "
        "all order statuses, consistent with the current dashboard revenue calculations."
    )


