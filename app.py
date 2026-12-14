import streamlit as st
import sqlite3
import os
import pandas as pd
import altair as alt

from datetime import datetime
from navigation import render_navigation
from database.db import create_tables


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="INVOXA | Dashboard",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(
    BASE_DIR,
    "database",
    "mohan_coolbar.db"
)


# ==========================================
# DATABASE FUNCTIONS
# ==========================================

def get_dashboard_data():

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        # Active customers
        cursor.execute("""
            SELECT COUNT(*)
            FROM customers
            WHERE is_active = 1
        """)
        active_customers = cursor.fetchone()[0]

        # Active products
        cursor.execute("""
            SELECT COUNT(*)
            FROM products
            WHERE is_active = 1
        """)
        active_products = cursor.fetchone()[0]

        # Active categories
        cursor.execute("""
            SELECT COUNT(DISTINCT category)
            FROM products
            WHERE is_active = 1
              AND category IS NOT NULL
              AND category != ''
        """)
        total_categories = cursor.fetchone()[0]

        # Total bills and revenue
        cursor.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(grand_total), 0)
            FROM bills
        """)
        total_bills, total_revenue = cursor.fetchone()

        # Monthly revenue
        cursor.execute("""
            SELECT
                billing_month,
                billing_year,
                SUM(grand_total)
            FROM bills
            GROUP BY billing_year, billing_month
        """)
        monthly_revenue = cursor.fetchall()

        # Recent bills
        cursor.execute("""
            SELECT
                bill_id,
                customer_name,
                billing_month,
                billing_year,
                grand_total,
                created_at
            FROM bills
            ORDER BY bill_id DESC
            LIMIT 8
        """)
        recent_bills = cursor.fetchall()

        return {
            "customers": active_customers,
            "products": active_products,
            "categories": total_categories,
            "bills": total_bills,
            "revenue": total_revenue,
            "monthly_revenue": monthly_revenue,
            "recent_bills": recent_bills
        }

    finally:
        connection.close()


# ==========================================
# MINIMAL LUXURY THEME
# ==========================================

st.html("""
<style>

.stApp {
    background-color: #050505;
    color: #F5F5F5;
}

[data-testid="stSidebar"] {
    background-color: #090909;
    border-right: 1px solid #262626;
}

[data-testid="stHeader"] {
    background-color: #050505;
}

.block-container {
    max-width: 1500px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

/* Typography */

h1, h2, h3 {
    color: #F5F5F5 !important;
    font-weight: 600 !important;
}

p {
    color: #929292;
}

/* Brand */

.brand {
    color: #BFC3C9;
    font-size: 21px;
    font-weight: 700;
    letter-spacing: 3px;
}

/* Welcome section */

.welcome-box {
    background: #111111;
    border: 1px solid #262626;
    border-radius: 16px;
    padding: 38px;
    margin-bottom: 35px;
}

.welcome-title {
    color: #F5F5F5;
    font-size: 34px;
    font-weight: 600;
    margin-bottom: 12px;
}

.welcome-subtitle {
    color: #929292;
    font-size: 14px;
}

/* Section headings */

.section-heading {
    color: #BFC3C9;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 2px;
    margin-bottom: 20px;
}

/* Metric cards */

.metric-card {
    background: #111111;
    border: 1px solid #262626;
    border-radius: 14px;
    padding: 25px;
    min-height: 150px;
    transition: border-color 0.2s ease;
}

.metric-card:hover {
    border-color: #BFC3C9;
}

.metric-label {
    color: #929292;
    font-size: 12px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 15px;
}

.metric-value {
    color: #F5F5F5;
    font-size: 30px;
    font-weight: 600;
}

.metric-caption {
    color: #BFC3C9;
    font-size: 12px;
    margin-top: 10px;
}

/* Sidebar */

[data-testid="stSidebar"] .stCaption {
    color: #777777;
}

[data-testid="stSidebar"] hr {
    border-color: #262626;
}

/* Divider */

hr {
    border-color: #262626;
}

/* Footer */

.footer {
    text-align: center;
    color: #666666;
    font-size: 11px;
    padding-top: 35px;
    letter-spacing: 1px;
}

</style>
""")


# ==========================================
# SHARED SIDEBAR NAVIGATION
# ==========================================

render_navigation()


# ==========================================
# INITIALIZE DATABASE
# ==========================================

# Create the database and required tables on first launch.
# Existing database records are preserved; no sample data is inserted.
create_tables()


# ==========================================
# LOAD DASHBOARD DATA
# ==========================================

try:

    data = get_dashboard_data()

except Exception as error:

    st.error(f"Unable to load dashboard data: {error}")
    st.stop()


# ==========================================
# DASHBOARD WELCOME SECTION
# ==========================================

current_date = datetime.now().strftime("%d %B %Y")

st.html(f"""
<div class="welcome-box">

    <div class="welcome-title">
        Welcome to INVOXA
    </div>

    <div class="welcome-subtitle">
        Your business at a glance.
        &nbsp; | &nbsp;
        {current_date}
    </div>

</div>
""")


# ==========================================
# METRIC CARD FUNCTION
# ==========================================

def metric_card(column, label, value, caption):

    with column:

        st.html(f"""
        <div class="metric-card">

            <div class="metric-label">
                {label}
            </div>

            <div class="metric-value">
                {value}
            </div>

            <div class="metric-caption">
                {caption}
            </div>

        </div>
        """)


# ==========================================
# BUSINESS OVERVIEW
# ==========================================

st.html("""
<div class="section-heading">
    BUSINESS OVERVIEW
</div>
""")

col1, col2, col3, col4 = st.columns(4)

metric_card(
    col1,
    "Active Customers",
    f"{data['customers']:,}",
    "Registered customers"
)

metric_card(
    col2,
    "Active Products",
    f"{data['products']:,}",
    "Available products"
)

metric_card(
    col3,
    "Total Bills",
    f"{data['bills']:,}",
    "Bills generated"
)

metric_card(
    col4,
    "Total Revenue",
    f"₹{data['revenue']:,.2f}",
    "Recorded bill totals"
)


st.write("")


# ==========================================
# SECONDARY BUSINESS OVERVIEW
# ==========================================

col1, col2 = st.columns(2)

with col1:

    st.html("""
    <div class="section-heading">
        PRODUCT CATEGORIES
    </div>
    """)

    st.html(f"""
    <div class="metric-card">

        <div class="metric-label">
            Available Categories
        </div>

        <div class="metric-value">
            {data['categories']:,}
        </div>

        <div class="metric-caption">
            Categories with active products
        </div>

    </div>
    """)


with col2:

    st.html("""
    <div class="section-heading">
        BUSINESS STATUS
    </div>
    """)

    st.html("""
    <div class="metric-card">

        <div class="metric-label">
            Application Status
        </div>

        <div class="metric-value">
            Active
        </div>

        <div class="metric-caption">
            Local database connected
        </div>

    </div>
    """)


st.write("")
st.divider()


# ==========================================
# MONTHLY REVENUE ANALYTICS
# ==========================================

st.html("""
<div class="section-heading">
    REVENUE ANALYTICS
</div>
""")

if data["monthly_revenue"]:

    chart_data = []

    for month, year, revenue in data["monthly_revenue"]:

        try:

            try:
                month_date = datetime.strptime(
                    f"{month} {year}",
                    "%B %Y"
                )
            except ValueError:
                month_date = datetime.strptime(
                    f"{month} {year}",
                    "%b %Y"
                )

            chart_data.append({
                "Month": f"{month_date.strftime('%b')} {year}",
                "Sort_Date": month_date,
                "Revenue": float(revenue)
            })

        except (ValueError, TypeError):
            continue

    if chart_data:

        chart_df = pd.DataFrame(chart_data)

        chart_df = chart_df.sort_values("Sort_Date")

        month_order = chart_df["Month"].tolist()

        chart_df = chart_df[
            ["Month", "Revenue"]
        ]

        st.html("""
        <div class="metric-card"
             style="margin-bottom:20px;">

            <div class="metric-label">
                MONTHLY BUSINESS PERFORMANCE
            </div>

            <div class="metric-caption">
                Revenue generated for each billing month
            </div>

        </div>
        """)

        chart = (

            alt.Chart(chart_df)

            .mark_line(
                color="#BFC3C9",
                strokeWidth=3,
                point=alt.OverlayMarkDef(
                    filled=True,
                    color="#BFC3C9",
                    size=90
                )
            )

            .encode(

                x=alt.X(
                    "Month:N",
                    sort=month_order,
                    axis=alt.Axis(
                        title=None,
                        labelAngle=0,
                        labelColor="#929292"
                    )
                ),

                y=alt.Y(
                    "Revenue:Q",
                    title="Revenue (₹)",
                    axis=alt.Axis(
                        labelColor="#929292",
                        gridColor="#262626"
                    )
                ),

                tooltip=[
                    alt.Tooltip(
                        "Month:N",
                        title="Billing Month"
                    ),

                    alt.Tooltip(
                        "Revenue:Q",
                        title="Revenue",
                        format=",.2f"
                    )
                ]

            )

            .properties(
                height=350
            )

            .configure_view(
                stroke=None
            )

            .configure_axis(
                domainColor="#262626"
            )

        )

        st.altair_chart(
            chart,
            use_container_width=True
        )

    else:

        st.info("No valid monthly revenue data available.")

else:

    st.info("No billing records available yet.")


st.write("")
st.divider()


# ==========================================
# RECENT BILLING ACTIVITY
# ==========================================

st.html("""
<div class="section-heading">
    RECENT BILLING ACTIVITY
</div>
""")

if data["recent_bills"]:

    recent_df = pd.DataFrame(
        data["recent_bills"],
        columns=[
            "Bill ID",
            "Customer",
            "Billing Month",
            "Year",
            "Grand Total",
            "Created At"
        ]
    )

    recent_df["Bill ID"] = recent_df[
        "Bill ID"
    ].apply(lambda value: f"#{value}")

    recent_df["Grand Total"] = recent_df[
        "Grand Total"
    ].apply(lambda value: f"₹{value:,.2f}")

    st.dataframe(
        recent_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No recent bills found.")


# ==========================================
# FOOTER
# ==========================================

st.html("""
<div class="footer">

    INVOXA SMART RETAIL BILLING
    &nbsp; • &nbsp;
    BUILT FOR BETTER BUSINESS MANAGEMENT

</div>
""")