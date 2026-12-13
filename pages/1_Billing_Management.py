import streamlit as st
import pandas as pd
import os
import html
import re

from io import BytesIO
from datetime import date

from fpdf import FPDF
from database.customer_manager import get_customers, add_customer
from database.billing_manager import save_bill
from database.db import get_connection
from navigation import render_navigation

from database.product_manager import (
    add_product,
    add_variant,
    get_categories,
    get_products_by_category,
    get_variants
)

st.set_page_config(
    page_title="INVOXA | Billing Management",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# SHARED SIDEBAR NAVIGATION
# ==========================================

render_navigation()

# ==========================================
# MOHAN COOLBAR - PITCH BLACK THEME
# ==========================================

st.markdown("""
<style>

/* ==========================================
   MOHAN COOLBAR — MINIMAL LUXURY THEME
   ========================================== */

:root {
    --bg: #050505;
    --sidebar: #090909;
    --card: #111111;
    --border: #262626;
    --accent: #BFC3C9;
    --text: #F5F5F5;
    --muted: #929292;
}

/* Application background */
.stApp {
    background: var(--bg);
    color: var(--text);
}

/* Main content layout */
.main .block-container {
    max-width: 1500px;
    padding: 2.2rem 3rem 3rem 3rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--sidebar);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] > div {
    background: var(--sidebar);
}

[data-testid="stSidebar"] .stCaption,
[data-testid="stSidebar"] small {
    color: var(--muted) !important;
}

/* Typography */
h1, h2, h3, h4, h5, h6 {
    color: var(--text) !important;
    font-weight: 600 !important;
    letter-spacing: -0.35px;
}

p, label, .stMarkdown, [data-testid="stWidgetLabel"] {
    color: var(--text);
}

.stCaption, [data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
}

/* Inputs */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: #0D0D0D !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 7px !important;
}

.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
}

/* Select boxes */
[data-baseweb="select"] > div {
    background: #0D0D0D !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 7px !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"] {
    background: #111111 !important;
}

/* All buttons — understated charcoal style */
.stButton button,
.stFormSubmitButton button,
.stDownloadButton button,
button[kind="primary"],
button[kind="secondary"] {
    background: #181818 !important;
    color: #D5D5D5 !important;
    border: 1px solid #3A3A3A !important;
    border-radius: 7px !important;
    font-weight: 500 !important;
    box-shadow: none !important;
    transition: background 0.18s ease, border-color 0.18s ease, color 0.18s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover,
button[kind="primary"]:hover,
button[kind="secondary"]:hover {
    background: #222222 !important;
    color: #F0F0F0 !important;
    border-color: #505050 !important;
    box-shadow: none !important;
}

.stButton button:disabled,
.stFormSubmitButton button:disabled,
.stDownloadButton button:disabled {
    background: #141414 !important;
    color: #777777 !important;
    border-color: #303030 !important;
    opacity: 0.65 !important;
}

/* Generate PDF button follows the same restrained style. */
.st-key-generate_pdf_button_area div[data-testid="stButton"] > button {
    background: #181818 !important;
    color: #D5D5D5 !important;
    border: 1px solid #3A3A3A !important;
}

.st-key-generate_pdf_button_area div[data-testid="stButton"] > button:hover {
    background: #222222 !important;
    color: #F0F0F0 !important;
    border-color: #505050 !important;
}

/* Metrics and cards */
[data-testid="stMetric"] {
    background: var(--card);
    padding: 18px 20px;
    border: 1px solid var(--border);
    border-radius: 10px;
}

[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
}

[data-testid="stMetricValue"] {
    color: var(--accent) !important;
}

/* Tables */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 9px;
}

/* Expanders and containers */
[data-testid="stExpander"],
[data-testid="stVerticalBlockBorderWrapper"] > div {
    border-color: var(--border) !important;
    border-radius: 9px !important;
}

/* Dividers */
hr {
    border-color: var(--border) !important;
}

/* Alerts */
[data-testid="stAlert"] {
    background: #101010;
    border: 1px solid var(--border);
    border-radius: 8px;
}

/* Checkbox / radio */
.stCheckbox input,
.stRadio input {
    accent-color: var(--accent);
}

/* Sidebar links */
[data-testid="stSidebar"] a {
    color: var(--text) !important;
}

[data-testid="stSidebar"] a:hover {
    color: var(--accent) !important;
}

/* Remove excess visual effects */
* {
    box-shadow: none;
}

</style>
""", unsafe_allow_html=True)

st.title("Billing Management")
st.subheader("Create monthly customer bills and manage billing details.")

# Prefer the standard Noto Sans Tamil font for a cleaner, more consistent PDF.
# Fall back to the Tamil UI font if the standard file is not present.
TAMIL_FONT_CANDIDATES = [
    os.path.join("Fonts", "NotoSansTamil-Regular.ttf"),
    os.path.join("Fonts", "NotoSansTamilUI-Regular.ttf"),
]
FONT_PATH = next((path for path in TAMIL_FONT_CANDIDATES if os.path.exists(path)),
                 TAMIL_FONT_CANDIDATES[-1])
CURRENCY_FONT_PATH = os.path.join("Fonts", "NotoSans-Regular.ttf")
CURRENCY_BOLD_FONT_PATH = os.path.join("Fonts", "NotoSans-Bold.ttf")

# ==========================================
# CUSTOMER DETAILS - DATABASE INTEGRATION
# ==========================================

st.header("Customer Details")

customers = get_customers()

# Keep the customer chosen for this billing session selected after reruns.
saved_billing_customer_id = st.session_state.get("billing_customer_id")

customer_options = {
    customer[0]: customer
    for customer in customers
    if len(customer) < 6 or customer[5] == 1
}
customer_ids = list(customer_options.keys())

selected_customer_id = None

if customer_ids:
    default_index = 0
    if saved_billing_customer_id in customer_options:
        default_index = customer_ids.index(saved_billing_customer_id)

    selected_customer_id = st.selectbox(
        "Select Existing Customer",
        options=customer_ids,
        index=default_index,
        format_func=lambda customer_id: (
            f"{customer_options[customer_id][1]} - "
            f"{customer_options[customer_id][2]}"
        ),
        key=f"selected_customer_{saved_billing_customer_id or 'default'}"
    )

    selected_customer = customer_options[selected_customer_id]
    customer_name = selected_customer[1]
    customer_phone = selected_customer[2]

    st.success(f"Selected Customer: {customer_name}")
    st.text_input(
        "WhatsApp Number",
        value=customer_phone or "",
        disabled=True
    )
else:
    st.info("No registered customers found.")
    customer_name = ""
    customer_phone = ""

with st.expander("➕ Enter a New Customer"):
    new_customer_name = st.text_input(
        "New Customer Name",
        key="new_customer_name"
    )
    new_customer_phone = st.text_input(
        "New WhatsApp Number",
        key="new_customer_phone"
    )

    if st.button("Use New Customer"):
        clean_name = new_customer_name.strip()
        clean_phone = new_customer_phone.strip()

        if not clean_name:
            st.error("Please enter the customer name.")
        else:
            # Reuse an exact existing active customer rather than creating
            # a duplicate record.
            existing_customer_id = None
            for customer in get_customers():
                if len(customer) >= 6 and customer[5] == 0:
                    continue
                if (
                    str(customer[1]).strip().casefold() == clean_name.casefold()
                    and str(customer[2] or "").strip() == clean_phone
                ):
                    existing_customer_id = customer[0]
                    break

            if existing_customer_id is not None:
                customer_id = existing_customer_id
                add_message = "Existing customer selected."
            else:
                added, add_message = add_customer(clean_name, clean_phone)
                if added:
                    # Read back the inserted row to obtain its real SQLite ID.
                    refreshed_customers = get_customers()
                    matching = [
                        customer for customer in refreshed_customers
                        if str(customer[1]).strip().casefold() == clean_name.casefold()
                        and str(customer[2] or "").strip() == clean_phone
                    ]
                    customer_id = matching[-1][0] if matching else None
                else:
                    customer_id = None

            if customer_id is not None:
                st.session_state["billing_customer_id"] = customer_id
                st.session_state["billing_new_customer"] = True
                st.success(add_message)
                st.rerun()
            else:
                st.error(add_message or "Unable to register this customer.")

# Always resolve the final customer ID from the selected database customer.
if selected_customer_id is not None:
    selected_customer = customer_options[selected_customer_id]
    customer_name = selected_customer[1]
    customer_phone = selected_customer[2]

    st.info(f"New Customer: {customer_name}")

col3, col4 = st.columns(2)

with col3:
    billing_month = st.selectbox(
        "Billing Month",
        [
            "January", "February", "March", "April",
            "May", "June", "July", "August",
            "September", "October", "November", "December"
        ],
        index=date.today().month - 1
    )

with col4:
    billing_year = st.number_input(
        "Billing Year",
        min_value=2020,
        max_value=2100,
        value=date.today().year
    )


# Section names. By default, the bill uses only one section.
st.header("Bill Sections")
section_col1, section_col2 = st.columns(2)
with section_col1:
    section1_title = st.text_input("Section 1 Title", value="Section 1")
with section_col2:
    use_second_section = st.checkbox("Use a second section", value=False)
    if use_second_section:
        section2_title = st.text_input("Section 2 Title", value="Section 2")
    else:
        section2_title = "Section 2"
section_names = [section1_title.strip() or "Section 1"]
if use_second_section:
    second_name = section2_title.strip() or "Section 2"
    if second_name == section_names[0]:
        second_name = "Section 2"
    section_names.append(second_name)

# Item editor: with one section, every item is assigned to it automatically.
st.header("Item Details")
if use_second_section:
    st.info("Enter item names in Tamil or English and choose the section. For Days / Dates, enter a day count or comma-separated dates.")
    item_columns = [
    "Section",
    "Item Name (Tamil / English)",
    "Days / Dates",
    "Quantity per Day",
    "Price per Item (₹)"
]
    column_config = {
        "Section": st.column_config.SelectboxColumn("Section", options=section_names, required=True, default=section_names[0]),
        "Item Name (Tamil / English)": st.column_config.TextColumn("Item Name (Tamil / English)", required=False),
        "Days / Dates": st.column_config.TextColumn("Days / Dates"),
        "Quantity per Day": st.column_config.NumberColumn("Quantity per Day", min_value=0, step=1),
        "Price per Item (₹)": st.column_config.NumberColumn("Price per Item (₹)", min_value=0.0, step=1.0, format="%.2f"),
    }
else:
    st.info("All items will automatically be placed under the section title above. For Days / Dates, enter a day count or comma-separated dates.")
    item_columns = [
    "Item Name (Tamil / English)",
    "Days / Dates",
    "Quantity per Day",
    "Price per Item (₹)"
]
    column_config = {
        "Item Name (Tamil / English)": st.column_config.TextColumn("Item Name (Tamil / English)", required=False),
        "Days / Dates": st.column_config.TextColumn("Days / Dates"),
        "Quantity per Day": st.column_config.NumberColumn("Quantity per Day", min_value=0, step=1),
        "Price per Item (₹)": st.column_config.NumberColumn("Price per Item (₹)", min_value=0.0, step=1.0, format="%.2f"),
    }
# ==========================================
# PRODUCT SELECTION - DATABASE INTEGRATION
# ==========================================

st.header("Add Products to Bill")

categories = get_categories()

if not categories:
    st.warning("No products found. Please add products in Product Management.")

else:
    col1, col2 = st.columns(2)

    with col1:
        selected_category = st.selectbox(
            "Select Category",
            categories,
            key="billing_category"
        )

    products = get_products_by_category(selected_category)

    if products:
        product_names = sorted(set(product[1] for product in products))

        with col2:
            selected_product = st.selectbox(
                "Select Product",
                product_names,
                key="billing_product"
            )

        matching_products = [
            product for product in products
            if product[1] == selected_product
        ]

        brands = sorted(set(product[2] for product in matching_products))

        col3, col4 = st.columns(2)

        with col3:
            selected_brand = st.selectbox(
                "Select Brand / Type",
                brands,
                key="billing_brand"
            )

        selected_product_id = next(
            product[0] for product in matching_products
            if product[2] == selected_brand
        )

        variants = get_variants(selected_product_id)

        with col4:
            if variants:
                variant_options = {
                    f"{variant[1]} - ₹{variant[2]:.2f}": variant
                    for variant in variants
                }

                selected_variant_label = st.selectbox(
                    "Select Variant",
                    list(variant_options.keys()),
                    key="billing_variant"
                )

                selected_variant = variant_options[selected_variant_label]
                selected_price = float(selected_variant[2])

                st.success(f"Price per item: ₹{selected_price:.2f}")

                col5, col6 = st.columns(2)

                with col5:
                    product_days = st.text_input(
                        "Days / Dates",
                        key="billing_product_days"
                    )

                with col6:
                    product_quantity = st.number_input(
                        "Quantity per Day",
                        min_value=1,
                        step=1,
                        value=1,
                        key="billing_product_quantity"
                    )

                if use_second_section:
                    selected_section = st.selectbox(
                        "Select Bill Section",
                        section_names,
                        key="billing_product_section"
                    )
                else:
                    selected_section = section_names[0]

                if st.button("➕ Add Product to Bill"):
                    if not product_days.strip():
                        st.error("Please enter Days / Dates.")
                    else:
                        if "billing_product_rows" not in st.session_state:
                            st.session_state["billing_product_rows"] = []

                        st.session_state["billing_product_rows"].append({
                            "Section": selected_section,
                            "Item Name (Tamil / English)": (
                                f"{selected_product} - {selected_brand} - "
                                f"{selected_variant[1]}"
                            ),
                            "Days / Dates": product_days.strip(),
                            "Quantity per Day": product_quantity,
                            "Price per Item (₹)": selected_price
                        })

                        st.success("Product added to bill!")

            else:
                st.warning("No variants available for this product.")

    else:
        st.warning("No products available in this category.")


# ==========================================
# BILLING ITEM TABLE
# ==========================================

if use_second_section:
    item_columns = [
        "Section",
        "Item Name (Tamil / English)",
        "Days / Dates",
        "Quantity per Day",
        "Price per Item (₹)"
    ]
else:
    item_columns = [
        "Item Name (Tamil / English)",
        "Days / Dates",
        "Quantity per Day",
        "Price per Item (₹)"
    ]

if "billing_product_rows" not in st.session_state:
    st.session_state["billing_product_rows"] = []

items = pd.DataFrame(columns=item_columns)

if not use_second_section and not items.empty:
    items = items.drop(columns=["Section"])

items = items.reindex(columns=item_columns)

# ==========================================
# PRODUCT MANAGEMENT - MAIN BILLING PAGE
# ==========================================

with st.expander("➕ Add New Product / Update Product Details"):

    st.subheader("Product Information")

    with st.form("add_product_form"):

        col1, col2 = st.columns(2)

        with col1:
            product_category = st.text_input(
                "Product Category",
                placeholder="Example: Dairy"
            )

            product_name = st.text_input(
                "Product Name",
                placeholder="Example: Milk"
            )

        with col2:
            product_brand = st.text_input(
                "Brand / Type",
                placeholder="Example: Green"
            )

            variant_name = st.text_input(
                "Variant",
                placeholder="Example: 500 ml"
            )

        product_price = st.number_input(
            "Product Price (₹)",
            min_value=0.0,
            step=1.0
        )

        save_product = st.form_submit_button(
            "💾 Save Product",
            use_container_width=True
        )

        if save_product:

            if not product_category.strip() or not product_name.strip() or not variant_name.strip():
                st.error("Please enter Category, Product Name and Variant.")

            elif product_price <= 0:
                st.error("Please enter a valid product price.")

            else:
                add_product(
                    product_name.strip(),
                    product_category.strip(),
                    product_brand.strip()
                )

                available_products = get_products_by_category(
                    product_category.strip()
                )

                matching_product = next(
                    (
                        product for product in available_products
                        if product[1].strip().lower() == product_name.strip().lower()
                        and product[2].strip().lower() == product_brand.strip().lower()
                    ),
                    None
                )

                if matching_product:

                    success, message = add_variant(
                        matching_product[0],
                        variant_name.strip(),
                        product_price
                    )

                    if success:
                        st.success("Product and price saved successfully!")
                    else:
                        st.warning(message)

                else:
                    st.error("Unable to find the product. Please try again.")

# Add products selected from the product database
# PRODUCT ROWS + REMOVE ITEM + BILLING TABLE
# ==========================================

product_rows = st.session_state.get("billing_product_rows", [])


# Combine manually entered items and database products
product_df = pd.DataFrame(
    product_rows,
    columns=[
        "Section",
        "Item Name (Tamil / English)",
        "Days / Dates",
        "Quantity per Day",
        "Price per Item (₹)"
    ]
)

if not use_second_section:
    product_df = product_df.drop(columns=["Section"], errors="ignore")

combined_items = pd.concat(
    [items, product_df],
    ignore_index=True
)

st.subheader("Billing Items")

edited_items = st.data_editor(
    combined_items,
    num_rows="dynamic",
    width="stretch",
    key="billing_table_v2",
    column_config=column_config
)

# Remove a product from the billing list
if product_rows:
    st.subheader("Remove Item")

    remove_options = {
        f"{index + 1}. {row['Item Name (Tamil / English)']} | "
        f"Days: {row['Days / Dates']}": index
        for index, row in enumerate(product_rows)
    }

    selected_remove = st.selectbox(
        "Select item to remove",
        list(remove_options.keys()),
        key="remove_billing_item"
    )

    if st.button("🗑️ Remove Selected Item"):
        remove_index = remove_options[selected_remove]

        product_rows.pop(remove_index)

        st.session_state["billing_product_rows"] = product_rows

        st.session_state.pop("billing_table", None)

        st.success("Item removed successfully!")

        st.rerun()


def calculate_days(value):
    if pd.isna(value):
        return 0
    value = str(value).strip()
    if not value:
        return 0
    if value.isdigit():
        return int(value)
    return len([part.strip() for part in value.split(",") if part.strip()])

valid_items = []
for _, row in edited_items.iterrows():
    raw_name = row.get("Item Name (Tamil / English)", "")
    item_name = "" if pd.isna(raw_name) else str(raw_name).strip()
    if not item_name:
        continue
    days = calculate_days(row.get("Days / Dates", ""))
    quantity = float(row.get("Quantity per Day", 0) or 0)
    price = float(row.get("Price per Item (₹)", 0) or 0)
    total = days * quantity * price
    section = str(row.get("Section", section_names[0]))
    if section not in section_names or not use_second_section:
        section = section_names[0]
    valid_items.append({
        "Section": section,
        "Item Name (Tamil / English)": item_name,
        "Days / Dates": str(row.get("Days / Dates", "")),
        "Quantity per Day": quantity,
        "Price per Item (₹)": price,
        "Total Price (₹)": total
    })

billing_data = pd.DataFrame(valid_items)
# Calculate totals only for the sections currently enabled (one or two).
section_totals = {
    section: sum(item["Total Price (₹)"] for item in valid_items if item["Section"] == section)
    for section in section_names
}
current_month_total = sum(section_totals.values())

st.divider()
st.header("Previous Balance")
st.caption("Enter a positive amount for previous pending dues. Enter a negative amount for an advance or deduction.")
previous_balance = st.number_input("Previous Balance (₹)", value=0.0, step=100.0, format="%.2f")
grand_total = current_month_total + previous_balance

st.divider()
st.header("Billing Summary")
if not billing_data.empty:
    st.dataframe(billing_data, width="stretch", hide_index=True)
else:
    st.info("Add items to generate a bill.")

metric_cols = st.columns(len(section_names) + 1)
for index, section in enumerate(section_names):
    metric_cols[index].metric(f"{section} Total", f"₹{section_totals[section]:,.2f}")
metric_cols[-1].metric("Grand Total", f"₹{grand_total:,.2f}")

def generate_pdf():
    """Create a PDF with correctly shaped Tamil text and clearly aligned totals."""
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(12, 18, 12)

    pdf.add_font("TamilFont", fname=FONT_PATH)
    pdf.add_font("TamilFont", style="B", fname=FONT_PATH)
    pdf.add_font("Noto", fname=CURRENCY_FONT_PATH)
    pdf.add_font("Noto", style="B", fname=CURRENCY_BOLD_FONT_PATH)

    # Enable shaping; switch script/language when rendering each kind of text.
    pdf.set_text_shaping(True, script="taml", language="ta")
    pdf.c_margin = 1.8
    pdf.add_page()

    page_width = 186
    widths = [70, 28, 24, 31, 33]
    row_h = 9

    # PDF header: load the latest saved business profile from SQLite.
    # INVOXA is the software name and is intentionally not printed on customer bills.
    connection = get_connection()
    try:
        business_profile = connection.execute(
            """
            SELECT business_name, phone_number, alternate_phone, address
            FROM business_profile
            WHERE business_id = 1
            """
        ).fetchone()
    finally:
        connection.close()

    if business_profile:
        business_name, business_phone, alternate_phone, business_address = business_profile
    else:
        business_name, business_phone, alternate_phone, business_address = ("", "", "", "")

    business_name = (business_name or "").strip()
    business_phone = (business_phone or "").strip()
    alternate_phone = (alternate_phone or "").strip()
    business_address = (business_address or "").strip()

    pdf.set_text_shaping(True, script="latn", language="en")

    # Print the business name only when the owner has entered one.
    if business_name:
        if re.search(r"[\u0B80-\u0BFF]", business_name):
            pdf.set_text_shaping(True, script="taml", language="ta")
            pdf.set_font("TamilFont", size=20)
        else:
            pdf.set_text_shaping(True, script="latn", language="en")
            pdf.set_font("Noto", "B", 20)
        pdf.multi_cell(page_width, 10, business_name, align="C")

    # Print business phone numbers at an explicit PDF position.
    phone_parts = [
        number for number in (business_phone, alternate_phone)
        if number
    ]
    if phone_parts:
        pdf.set_text_shaping(True, script="latn", language="en")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Noto", size=10)

        phone_line = "Phone: " + " | ".join(phone_parts)
        phone_width = pdf.get_string_width(phone_line)
        phone_x = pdf.l_margin + (page_width - phone_width) / 2
        phone_y = pdf.get_y() + 5

        # Draw text directly at a measured coordinate, then move the cursor
        # below it so the following address/title cannot overlap.
        pdf.text(phone_x, phone_y, phone_line)
        pdf.set_y(phone_y + 3)

    # Address is optional; omit it entirely when left blank.
    if business_address:
        if re.search(r"[\u0B80-\u0BFF]", business_address):
            pdf.set_text_shaping(True, script="taml", language="ta")
            pdf.set_font("TamilFont", size=9)
        else:
            pdf.set_text_shaping(True, script="latn", language="en")
            pdf.set_font("Noto", size=9)
        pdf.multi_cell(page_width, 5, business_address, align="C")

    pdf.set_text_shaping(True, script="latn", language="en")
    pdf.set_font("Noto", size=9)
    pdf.cell(page_width, 6, "MONTHLY BILL", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # Customer name: place the label and value on separate lines so the
    # value is reliably visible for both Tamil and English names.
    pdf.set_text_shaping(True, script="latn", language="en")
    customer_name_text = str(customer_name).strip()
    if customer_name_text:
        pdf.set_font("Noto", "B", 9)
        pdf.cell(page_width, 5, "Customer Name:", new_x="LMARGIN", new_y="NEXT")
        if re.search(r"[\u0B80-\u0BFF]", customer_name_text):
            pdf.set_text_shaping(True, script="taml", language="ta")
            pdf.set_font("TamilFont", size=10)
        else:
            pdf.set_text_shaping(True, script="latn", language="en")
            pdf.set_font("Noto", size=10)
        pdf.cell(page_width, 6, customer_name_text, new_x="LMARGIN", new_y="NEXT")

    # Switch back to the Latin font for the remaining English details.
    pdf.set_text_shaping(True, script="latn", language="en")
    pdf.set_font("Noto", size=9)
    pdf.cell(page_width, 5, f"WhatsApp Number: {customer_phone}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(page_width, 5, f"Billing Month: {billing_month} {billing_year}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(page_width, 5, f"Bill Created: {date.today().strftime('%d-%m-%Y')}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Table header
    pdf.set_fill_color(220, 235, 250)
    pdf.set_text_color(23, 43, 77)
    pdf.set_font("Noto", "B", 9)
    headers = ["Item Name (Tamil / English)", "Days / Dates", "Qty / Day", "Price (₹)", "Total (₹)"]
    for w, label in zip(widths, headers):
        pdf.cell(w, row_h, label, border=1, fill=True)
    pdf.ln(row_h)
    pdf.set_text_color(0, 0, 0)

    def draw_row(values, fills=None, bold=False, aligns=None, height=row_h, item_name=False):
        if fills:
            pdf.set_fill_color(*fills)
        pdf.set_text_color(0, 0, 0)

        for i, (w, value) in enumerate(zip(widths, values)):
            align = aligns[i] if aligns else ("R" if i >= 3 else "L")
            if item_name and i == 0:
                item_text = str(value)
                has_tamil = bool(re.search(r"[\u0B80-\u0BFF]", item_text))


                if has_tamil:
                    pdf.set_text_shaping(
                        True,
                        script="taml",
                        language="tam"
                    )
                    pdf.set_font("TamilFont", size=10)
                    
                else:
                    pdf.set_text_shaping(True, script="latn", language="en")
                    pdf.set_font("Noto", style="B" if bold else "", size=9)
            else:
                pdf.set_text_shaping(True, script="latn", language="en")
                pdf.set_font("Noto", style="B" if bold else "", size=9)
            pdf.cell(w, height, str(value), border=1, align=align, fill=bool(fills))
        pdf.ln(height)

    def draw_section_header(section):
        pdf.set_fill_color(232, 238, 247)
        pdf.set_text_color(0, 0, 0)

        has_tamil = bool(re.search(r"[\u0B80-\u0BFF]", str(section)))

        if has_tamil:
            pdf.set_text_shaping(True, script="taml", language="ta")
            pdf.set_font("TamilFont", size=10)
        else:
            pdf.set_text_shaping(True, script="latn", language="en")
            pdf.set_font("Noto", style="B", size=10)

        pdf.cell(
            sum(widths),
            row_h,
            str(section),
            border=1,
            align="L",
            fill=True
    )

        pdf.ln(row_h)

    def draw_total_row(label, amount, fill_color=(245, 245, 245), tamil_label=False):
        """Render total labels in a suitable font and amount in its own aligned cell."""
        pdf.set_fill_color(*fill_color)
        pdf.set_text_color(0, 0, 0)

        label_width = sum(widths[:-1])
        if tamil_label:
            pdf.set_text_shaping(True, script="taml", language="ta")
            pdf.set_font("TamilFont", size=9)
        else:
            pdf.set_text_shaping(True, script="latn", language="en")
            pdf.set_font("Noto", "B", 9)

        pdf.cell(label_width, row_h, str(label), border=1, align="R", fill=True)

        pdf.set_text_shaping(True, script="latn", language="en")
        pdf.set_font("Noto", "B", 9)
        pdf.cell(widths[-1], row_h, str(amount), border=1, align="R", fill=True)
        pdf.ln(row_h)

    for section in section_names:
        section_items = [item for item in valid_items if item["Section"] == section]
        if not section_items:
            continue

        draw_section_header(section)

        for item in section_items:
            draw_row([
                item["Item Name (Tamil / English)"],
                item["Days / Dates"],
                f"{item['Quantity per Day']:g}",
                f"₹{item['Price per Item (₹)']:,.2f}",
                f"₹{item['Total Price (₹)']:,.2f}"
            ], aligns=["L", "L", "C", "R", "R"], item_name=True)

        # If section name contains Tamil, use a Tamil-capable font for the label.
        has_tamil = bool(re.search(r"[\u0B80-\u0BFF]", section))
        section_total_label = f"{section} மொத்தம்" if has_tamil else f"{section} Total"
        draw_total_row(
            section_total_label,
            f"₹{section_totals[section]:,.2f}",
            tamil_label=has_tamil
        )

    # Keep the monthly, previous-balance, and grand-total summary together.
    summary_height = (3 * row_h) + 8
    if pdf.get_y() + summary_height > pdf.page_break_trigger:
        pdf.add_page()

    draw_total_row("Monthly Total", f"₹{current_month_total:,.2f}")
    draw_total_row(
        "Previous Balance",
        f"₹{previous_balance:,.2f}",
        fill_color=(220, 220, 220)
    )
    draw_total_row(
        "Grand Total",
        f"₹{grand_total:,.2f}",
        fill_color=(170, 220, 235)
    )

    pdf.ln(8)
    pdf.set_text_shaping(True, script="latn", language="en")
    pdf.set_font("Noto", size=9)
    pdf.cell(page_width, 6, "Thank you for shopping with us!")
    return BytesIO(pdf.output())

st.divider()
st.header("Generate Customer Bill")

with st.container(key="generate_pdf_button_area"):
    if st.button("Generate PDF Bill", key="generate_pdf_bill"):
        if selected_customer_id is None:
            st.error("Please select or register a customer before generating the bill.")
        elif not customer_name.strip():
            st.error("Please enter the customer name.")
        elif billing_data.empty:
            st.error("Please add at least one item.")
        elif not os.path.exists(FONT_PATH):
            st.error("Tamil font not found. Please check Fonts/NotoSansTamilUI-Regular.ttf.")
        elif not os.path.exists(CURRENCY_FONT_PATH) or not os.path.exists(CURRENCY_BOLD_FONT_PATH):
            st.error("Currency font files are missing. Add NotoSans-Regular.ttf and NotoSans-Bold.ttf to Fonts.")
        else:
            # Prepare billing items for database storage
            items = []

            for _, row in billing_data.iterrows():
                items.append({
                    "section_name": row["Section"],
                    "item_name": row["Item Name (Tamil / English)"],
                    "days": row["Days / Dates"],
                    "quantity": row["Quantity per Day"],
                    "price": row["Price per Item (₹)"],
                    "total": row["Total Price (₹)"]
                })

            # Save bill and items to SQLite
            success, message, bill_id = save_bill(
                selected_customer_id,
                customer_name,
                customer_phone,
                billing_month,
                billing_year,
                current_month_total,
                previous_balance,
                grand_total,
                items
            )

            if success:
                st.success(f"Bill saved successfully! Bill ID: {bill_id}")

                # Generate the original PDF
                pdf_file = generate_pdf()

                st.download_button(
                    label="📥 Download PDF Bill",
                    data=pdf_file,
                    file_name=f"{customer_name}_{billing_month}_{billing_year}.pdf",
                    mime="application/pdf"
                )

                st.success("PDF bill generated successfully!")

            else:
                st.error(message)
