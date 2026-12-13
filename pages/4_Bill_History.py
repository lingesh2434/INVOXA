import streamlit as st
import pandas as pd
import os
import re

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="INVOXA | Bill History",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

from navigation import render_navigation
from io import BytesIO
from fpdf import FPDF
from database.db import get_connection

render_navigation()

# ==========================================
# PDF FONT CONFIGURATION
# ==========================================

FONT_PATH = os.path.join("Fonts", "NotoSansTamil-Regular.ttf")
CURRENCY_FONT_PATH = os.path.join("Fonts", "NotoSans-Regular.ttf")
CURRENCY_BOLD_FONT_PATH = os.path.join("Fonts", "NotoSans-Bold.ttf")


# ==========================================
# GENERATE PDF FOR A PREVIOUSLY SAVED BILL
# ==========================================

def generate_previous_bill_pdf(bill, items):
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(12, 15, 12)

    pdf.add_font("TamilFont", fname=FONT_PATH)
    pdf.add_font("Noto", fname=CURRENCY_FONT_PATH)
    pdf.add_font("Noto", style="B", fname=CURRENCY_BOLD_FONT_PATH)

    pdf.add_page()
    page_width = 186

    # Load the latest business details saved in Business Profile & Settings.
    profile_connection = get_connection()
    try:
        business_profile = profile_connection.execute(
            """
            SELECT business_name, phone_number, alternate_phone, address
            FROM business_profile
            WHERE business_id = 1
            """
        ).fetchone()
    finally:
        profile_connection.close()

    if business_profile:
        business_name, business_phone, alternate_phone, business_address = business_profile
    else:
        business_name, business_phone, alternate_phone, business_address = ("", "", "", "")

    business_name = (business_name or "").strip()
    business_phone = (business_phone or "").strip()
    alternate_phone = (alternate_phone or "").strip()
    business_address = (business_address or "").strip()

    # Print the business name only if one has been entered.
    if business_name:
        if re.search(r"[\\u0B80-\\u0BFF]", business_name):
            pdf.set_text_shaping(True, script="taml", language="tam")
            pdf.set_font("TamilFont", size=20)
        else:
            pdf.set_text_shaping(True, script="latn", language="en")
            pdf.set_font("Noto", "B", 20)
        pdf.cell(page_width, 12, business_name, align="C", new_x="LMARGIN", new_y="NEXT")

    # Display only the business phone numbers that are available.
    phone_parts = [number for number in (business_phone, alternate_phone) if number]
    if phone_parts:
        pdf.set_text_shaping(True, script="latn", language="en")
        pdf.set_font("Noto", size=9)
        phone_line = "Phone: " + " | ".join(phone_parts)
        phone_width = pdf.get_string_width(phone_line)
        phone_x = pdf.l_margin + (page_width - phone_width) / 2
        phone_y = pdf.get_y() + 2
        pdf.text(phone_x, phone_y, phone_line)
        pdf.set_y(phone_y + 4)

    # Address is optional and is omitted when blank.
    if business_address:
        if re.search(r"[\\u0B80-\\u0BFF]", business_address):
            pdf.set_text_shaping(True, script="taml", language="tam")
            pdf.set_font("TamilFont", size=9)
        else:
            pdf.set_text_shaping(True, script="latn", language="en")
            pdf.set_font("Noto", size=9)
        pdf.multi_cell(page_width, 5, business_address, align="C")

    pdf.set_text_shaping(True, script="latn", language="en")
    pdf.set_font("Noto", "B", 14)
    pdf.cell(page_width, 8, "MONTHLY BILL", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    pdf.set_font("Noto", "B", 10)
    pdf.cell(35, 7, "Customer:")
    pdf.set_font("Noto", size=10)
    pdf.cell(0, 7, str(bill["customer_name"]), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Noto", "B", 10)
    pdf.cell(35, 7, "WhatsApp:")
    pdf.set_font("Noto", size=10)
    pdf.cell(0, 7, str(bill["whatsapp_number"]), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Noto", "B", 10)
    pdf.cell(35, 7, "Billing Period:")
    pdf.set_font("Noto", size=10)
    pdf.cell(
        0, 7,
        f'{bill["billing_month"]} {bill["billing_year"]}',
        new_x="LMARGIN", new_y="NEXT"
    )

    pdf.set_font("Noto", size=9)
    pdf.cell(
        0, 7, f'Bill Created: {bill["created_at"]}',
        new_x="LMARGIN", new_y="NEXT"
    )
    pdf.ln(6)

    pdf.set_font("Noto", "B", 12)
    pdf.cell(0, 8, "PURCHASED ITEMS", new_x="LMARGIN", new_y="NEXT")

    widths = [65, 30, 25, 30, 36]
    headers = ["Product", "Days", "Qty", "Price", "Total"]

    pdf.set_fill_color(220, 235, 250)
    pdf.set_font("Noto", "B", 9)
    for width, heading in zip(widths, headers):
        pdf.cell(width, 9, heading, border=1, fill=True, align="C")
    pdf.ln(9)

    for _, item in items.iterrows():
        pdf.set_font("TamilFont", size=9)
        pdf.set_text_shaping(True, script="taml", language="tam")
        pdf.cell(widths[0], 9, str(item["Product"]), border=1)

        pdf.set_text_shaping(True, script="latn", language="en")
        pdf.set_font("Noto", size=9)
        values = [
            str(item["Days"]),
            str(item["Quantity"]),
            f'Rs. {float(item["Price"]):.2f}',
            f'Rs. {float(item["Total"]):.2f}'
        ]
        for width, value in zip(widths[1:], values):
            pdf.cell(width, 9, value, border=1, align="R")
        pdf.ln(9)

    pdf.ln(8)
    summary = [
        ("Monthly Total", bill["monthly_total"]),
        ("Previous Balance", bill["previous_balance"]),
        ("Grand Total", bill["grand_total"])
    ]

    for label, amount in summary:
        pdf.set_font("Noto", "B", 10)
        pdf.cell(120, 9, label, border=1)
        pdf.cell(66, 9, f'Rs. {float(amount):,.2f}', border=1, align="R")
        pdf.ln(9)

    pdf.ln(10)
    pdf.set_font("Noto", size=9)
    pdf.cell(page_width, 7, "Thank you for shopping with us!", align="C")

    return BytesIO(pdf.output())


# ==========================================
# MINIMAL LUXURY — DASHBOARD-MATCHED THEME
# ==========================================

st.markdown("""
<style>
:root {
    --bg:#050505;
    --sidebar:#090909;
    --card:#111111;
    --border:#262626;
    --accent:#BFC3C9;
    --text:#F5F5F5;
    --muted:#929292;
}
.stApp {background:var(--bg);color:var(--text);}
.main .block-container {max-width:1500px;padding:2.2rem 3rem 3rem;}
[data-testid="stSidebar"],[data-testid="stSidebar"] > div {
    background:var(--sidebar);border-right:1px solid var(--border);
}
h1,h2,h3,h4,h5,h6 {
    color:var(--text)!important;font-weight:600!important;letter-spacing:-.35px;
}
p,label,.stMarkdown,[data-testid="stWidgetLabel"] {color:var(--text);}
.stCaption,[data-testid="stCaptionContainer"] {color:var(--muted)!important;}
.page-hero {
    background:var(--card);border:1px solid var(--border);
    border-radius:16px;padding:30px 34px;margin:4px 0 30px;
}
.page-hero-title {
    color:var(--text);font-size:32px;font-weight:600;
    letter-spacing:-.7px;margin:0 0 10px;
}
.page-hero-subtitle {color:var(--muted);font-size:14px;margin:0;}
.stTextInput input,.stNumberInput input,.stDateInput input,.stTextArea textarea {
    background:#0D0D0D!important;color:var(--text)!important;
    border:1px solid var(--border)!important;border-radius:8px!important;
}
.stTextInput input:focus,.stNumberInput input:focus,.stTextArea textarea:focus {
    border-color:var(--accent)!important;box-shadow:0 0 0 1px var(--accent)!important;
}
[data-baseweb="select"] > div {
    background:#0D0D0D!important;border:1px solid var(--border)!important;
    color:var(--text)!important;border-radius:8px!important;
}
[data-baseweb="popover"],[data-baseweb="menu"] {background:#111!important;}
.stButton button,.stFormSubmitButton button,.stDownloadButton button {
    background:#181818!important;color:#D5D5D5!important;
    border:1px solid #3A3A3A!important;border-radius:7px!important;
    font-weight:500!important;min-height:40px;box-shadow:none!important;
}
.stButton button:hover,.stFormSubmitButton button:hover,.stDownloadButton button:hover {
    background:#222222!important;color:#F0F0F0!important;
    border-color:#505050!important;box-shadow:none!important;
}
[data-testid="stMetric"] {
    background:var(--card);padding:20px 22px;
    border:1px solid var(--border);border-radius:12px;
}
[data-testid="stMetricLabel"] {color:var(--muted)!important;}
[data-testid="stMetricValue"] {color:var(--text)!important;}
[data-testid="stForm"],[data-testid="stExpander"],
[data-testid="stVerticalBlockBorderWrapper"] > div {
    border-color:var(--border)!important;border-radius:10px!important;
}
[data-testid="stDataFrame"],[data-testid="stTable"] {
    background:var(--card);border:1px solid var(--border);border-radius:10px;
}
[data-testid="stAlert"] {background:#101010;border:1px solid var(--border);border-radius:9px;}
hr {border-color:var(--border)!important;}
[data-testid="stSidebar"] .stCaption,[data-testid="stSidebar"] small {color:var(--muted)!important;}
[data-testid="stSidebar"] a {color:var(--text)!important;}
[data-testid="stSidebar"] a:hover {color:var(--accent)!important;}
</style>
""", unsafe_allow_html=True)

# ==========================================
# PAGE HEADER
# ==========================================

st.markdown("""
<div class="page-hero">
    <div class="page-hero-title">Bill History</div>
    <p class="page-hero-subtitle">
        View previously generated customer bills and their details.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# LOAD BILLS
# ==========================================

connection = get_connection()
try:
    bills = pd.read_sql_query("""
        SELECT
            bill_id,
            customer_id,
            customer_name,
            whatsapp_number,
            billing_month,
            billing_year,
            monthly_total,
            previous_balance,
            grand_total,
            created_at
        FROM bills
        ORDER BY bill_id DESC
    """, connection)
finally:
    connection.close()


if bills.empty:
    st.info("No bills have been generated yet.")

else:
    # ==========================================
    # BILL OVERVIEW
    # ==========================================

    st.markdown(
        '<div style="color:#BFC3C9;font-size:12px;font-weight:600;'
        'letter-spacing:2px;margin-bottom:16px;">BILLING OVERVIEW</div>',
        unsafe_allow_html=True
    )

    metric_col1, metric_col2, metric_col3 = st.columns(3)
    with metric_col1:
        st.metric("TOTAL BILLS", len(bills))
    with metric_col2:
        st.metric("TOTAL RECORDED REVENUE", f'₹{bills["grand_total"].sum():,.2f}')
    with metric_col3:
        st.metric("CUSTOMERS BILLED", bills["customer_id"].nunique())

    # ==========================================
    # SEARCH FILTERS
    # ==========================================

    st.markdown(
        '<div style="color:#BFC3C9;font-size:12px;font-weight:600;'
        'letter-spacing:2px;margin:28px 0 12px;">FIND A BILL</div>',
        unsafe_allow_html=True
    )
    st.subheader("Search Bills")

    col1, col2, col3 = st.columns(3)
    with col1:
        customer_search = st.text_input(
            "Search Customer",
            placeholder="Enter customer name"
        )
    with col2:
        available_months = ["All"] + sorted(
            bills["billing_month"].dropna().unique().tolist()
        )
        selected_month = st.selectbox("Billing Month", available_months)
    with col3:
        available_years = ["All"] + sorted(
            bills["billing_year"].dropna().unique().tolist(),
            reverse=True
        )
        selected_year = st.selectbox("Billing Year", available_years)

    filtered_bills = bills.copy()

    if customer_search:
        filtered_bills = filtered_bills[
            filtered_bills["customer_name"].str.contains(
                customer_search, case=False, na=False
            )
        ]
    if selected_month != "All":
        filtered_bills = filtered_bills[
            filtered_bills["billing_month"] == selected_month
        ]
    if selected_year != "All":
        filtered_bills = filtered_bills[
            filtered_bills["billing_year"] == selected_year
        ]

    st.divider()

    # ==========================================
    # SAVED BILLS TABLE
    # ==========================================

    st.subheader("Saved Bills")
    st.caption("Browse saved bills matching your selected filters.")

    st.dataframe(
        filtered_bills,
        use_container_width=True,
        hide_index=True
    )
    st.write(f"Total bills found: **{len(filtered_bills)}**")

    st.divider()

    # ==========================================
    # INDIVIDUAL BILL DETAILS
    # ==========================================

    st.subheader("View Individual Bill")

    if not filtered_bills.empty:
        bill_options = {
            f"Bill #{row.bill_id} | {row.customer_name} | "
            f"{row.billing_month} {row.billing_year} | "
            f"₹{row.grand_total:.2f}": row.bill_id
            for row in filtered_bills.itertuples()
        }

        selected_bill_label = st.selectbox(
            "Select a Bill",
            list(bill_options.keys())
        )
        selected_bill_id = bill_options[selected_bill_label]

        connection = get_connection()
        try:
            bill_items = pd.read_sql_query("""
                SELECT
                    section_name AS Section,
                    item_name AS Product,
                    days AS Days,
                    quantity AS Quantity,
                    price AS Price,
                    total AS Total
                FROM bill_items
                WHERE bill_id = ?
            """, connection, params=(selected_bill_id,))
        finally:
            connection.close()

        bill_details = filtered_bills[
            filtered_bills["bill_id"] == selected_bill_id
        ].iloc[0]

        st.markdown(
            '<div style="color:#BFC3C9;font-size:12px;font-weight:600;'
            'letter-spacing:2px;margin:24px 0 12px;">SELECTED BILL DETAILS</div>',
            unsafe_allow_html=True
        )

        st.markdown("### Bill Details")
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Monthly Total", f'₹{bill_details["monthly_total"]:,.2f}')
        metric2.metric("Previous Balance", f'₹{bill_details["previous_balance"]:,.2f}')
        metric3.metric("Grand Total", f'₹{bill_details["grand_total"]:,.2f}')

        detail_col1, detail_col2 = st.columns(2)
        with detail_col1:
            st.write(f'**Customer:** {bill_details["customer_name"]}')
            st.write(f'**WhatsApp:** {bill_details["whatsapp_number"]}')
        with detail_col2:
            st.write(
                f'**Billing Period:** {bill_details["billing_month"]} '
                f'{bill_details["billing_year"]}'
            )
            st.write(f'**Bill Created:** {bill_details["created_at"]}')

        st.markdown("### Purchased Items")
        st.dataframe(
            bill_items,
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("Download Previous Bill")

        pdf_file = generate_previous_bill_pdf(bill_details, bill_items)

        safe_customer_name = "".join(
            c for c in str(bill_details["customer_name"])
            if c.isalnum() or c in (" ", "_", "-")
        ).strip()

        st.download_button(
            label="Download Previous Bill PDF",
            data=pdf_file.getvalue(),
            file_name=(
                f"{safe_customer_name}_"
                f'{bill_details["billing_month"]}_'
                f'{bill_details["billing_year"]}.pdf'
            ),
            mime="application/pdf",
            key=f"download_bill_{selected_bill_id}",
            use_container_width=True
        )
    else:
        st.warning("No bills match your search.")

    # ==========================================
    # DELETE BILL
    # ==========================================

    st.divider()
    st.subheader("Delete a Bill")
    st.caption(
        "Permanently delete an unwanted bill and its purchased-item records. "
        "The customer record will not be deleted."
    )

    if not filtered_bills.empty:
        delete_bill_options = {
            f'Bill #{row.bill_id} | {row.customer_name} | '
            f'{row.billing_month} {row.billing_year} | '
            f'₹{row.grand_total:.2f}': int(row.bill_id)
            for row in filtered_bills.itertuples()
        }

        bill_to_delete_label = st.selectbox(
            "Choose a bill to delete",
            list(delete_bill_options.keys()),
            key="delete_bill_selection"
        )
        bill_to_delete_id = delete_bill_options[bill_to_delete_label]

        confirm_delete = st.checkbox(
            f"I understand that Bill #{bill_to_delete_id} will be permanently deleted.",
            key=f"confirm_delete_bill_{bill_to_delete_id}"
        )

        if st.button(
            "🗑️ Delete Selected Bill",
            type="primary",
            disabled=not confirm_delete,
            key="delete_selected_bill_button"
        ):
            delete_connection = get_connection()
            try:
                # Delete child rows first, then the bill. Customer data is untouched.
                with delete_connection:
                    delete_connection.execute(
                        "DELETE FROM bill_items WHERE bill_id = ?",
                        (bill_to_delete_id,)
                    )
                    cursor = delete_connection.execute(
                        "DELETE FROM bills WHERE bill_id = ?",
                        (bill_to_delete_id,)
                    )

                if cursor.rowcount:
                    st.success(
                        f"Bill #{bill_to_delete_id} and its bill items were deleted."
                    )
                    st.rerun()
                else:
                    st.warning("That bill could not be found. Refresh and try again.")
            except Exception as error:
                st.error(f"Could not delete the bill: {error}")
            finally:
                delete_connection.close()
    else:
        st.info("No bills are available to delete with the current filters.")

