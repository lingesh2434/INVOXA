import streamlit as st

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Mohan Coolbar - Product Management",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

from navigation import render_navigation
from database.db import create_tables
from database.product_manager import (
    add_product,
    add_variant,
    get_products,
    get_variants,
    update_variant_price,
    deactivate_product
)

render_navigation()
create_tables()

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
.stButton button {
    background:var(--accent)!important;color:#050505!important;
    border:1px solid var(--accent)!important;border-radius:8px!important;
    font-weight:600!important;min-height:42px;
}
.stButton button:hover {
    background:#D7DADF!important;border-color:#D7DADF!important;color:#050505!important;
}

/* Subtle form submit buttons — matched to Customer Management */
.stFormSubmitButton button {
    background:#171717!important;
    color:#D5D5D5!important;
    border:1px solid #3A3A3A!important;
    border-radius:8px!important;
    font-weight:500!important;
    min-height:42px;
    box-shadow:none!important;
}
.stFormSubmitButton button:hover {
    background:#222222!important;
    color:#F5F5F5!important;
    border-color:#555555!important;
}
.stDownloadButton button {
    background:transparent!important;color:var(--accent)!important;
    border:1px solid var(--accent)!important;border-radius:8px!important;
}
[data-testid="stMetric"] {
    background:var(--card);padding:20px 22px;
    border:1px solid var(--border);border-radius:12px;
}
[data-testid="stMetricLabel"] {color:var(--muted)!important;}
[data-testid="stMetricValue"] {color:var(--text)!important;}
.stTabs [data-baseweb="tab-list"] {gap:8px;border-bottom:1px solid var(--border);}
.stTabs [data-baseweb="tab"] {color:var(--muted);background:transparent;border-radius:7px 7px 0 0;}
.stTabs [aria-selected="true"] {
    color:var(--accent)!important;border-bottom:2px solid var(--accent)!important;
}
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
    <div class="page-hero-title">Product Management</div>
    <p class="page-hero-subtitle">
        Manage categories, products, brands, variants and prices.
    </p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# PRODUCT OVERVIEW
# ==========================================

products = get_products()
categories = sorted(set(product[2] for product in products)) if products else []
variant_count = sum(len(get_variants(product[0])) for product in products)

st.markdown(
    '<div style="color:#BFC3C9;font-size:12px;font-weight:600;'
    'letter-spacing:2px;margin-bottom:16px;">PRODUCT OVERVIEW</div>',
    unsafe_allow_html=True
)

metric_col1, metric_col2, metric_col3 = st.columns(3)
with metric_col1:
    st.metric("ACTIVE PRODUCTS", len(products))
with metric_col2:
    st.metric("PRODUCT CATEGORIES", len(categories))
with metric_col3:
    st.metric("AVAILABLE VARIANTS", variant_count)

st.markdown(
    '<div style="color:#BFC3C9;font-size:12px;font-weight:600;'
    'letter-spacing:2px;margin:28px 0 12px;">PRODUCT OPERATIONS</div>',
    unsafe_allow_html=True
)

tab1, tab2, tab3 = st.tabs([
    "＋  Add Product",
    "▦  View Products",
    "₹  Manage Prices"
])

# ==========================================
# TAB 1 — ADD PRODUCT
# ==========================================

with tab1:
    st.header("Add New Product")
    st.caption("Create a product and assign its category and brand or type.")

    with st.form("product_form", clear_on_submit=True):
        category = st.text_input(
            "Category",
            placeholder="Example: Milk, Curd, Snacks"
        )
        product_name = st.text_input(
            "Product Name",
            placeholder="Example: Milk, Curd, Biscuits"
        )
        brand = st.text_input(
            "Brand / Type",
            placeholder="Example: Green, Orange, Dodla, Hatsun"
        )

        submitted = st.form_submit_button(
            "Save Product",
            use_container_width=True
        )

        if submitted:
            if not category.strip():
                st.error("Please enter a category.")
            elif not product_name.strip():
                st.error("Please enter a product name.")
            else:
                success, message = add_product(
                    product_name.strip(),
                    category.strip(),
                    brand.strip()
                )
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

# ==========================================
# TAB 2 — VIEW PRODUCTS
# ==========================================

with tab2:
    st.header("Available Products")
    st.caption("Browse products, review their variants and deactivate products when needed.")

    products = get_products()

    if products:
        categories = sorted(set(product[2] for product in products))
        selected_category = st.selectbox(
            "Filter by Category",
            ["All Categories"] + categories
        )

        filtered_products = (
            products if selected_category == "All Categories"
            else [p for p in products if p[2] == selected_category]
        )

        st.write(f"Products displayed: {len(filtered_products)}")

        for product in filtered_products:
            product_id, name, category, brand = product
            display_name = f"{name} - {brand}" if brand else name

            with st.expander(f"{display_name}  |  {category}"):
                detail_col1, detail_col2 = st.columns(2)
                with detail_col1:
                    st.write(f"**Product ID:** {product_id}")
                    st.write(f"**Product:** {name}")
                with detail_col2:
                    st.write(f"**Category:** {category}")
                    st.write(f"**Brand / Type:** {brand or 'Not specified'}")

                variants = get_variants(product_id)
                if variants:
                    st.markdown("**Available Variants**")
                    st.table([
                        {
                            "Variant": variant[1],
                            "Price": f"₹{variant[2]:.2f}"
                        }
                        for variant in variants
                    ])
                else:
                    st.info("No variants added yet.")

                if st.button(
                    "Deactivate Product",
                    key=f"deactivate_{product_id}",
                    use_container_width=True
                ):
                    success, message = deactivate_product(product_id)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
    else:
        st.info("No products available. Add your first product.")

# ==========================================
# TAB 3 — MANAGE PRICES
# ==========================================

with tab3:
    st.header("Manage Product Variants & Prices")
    st.caption("Add product sizes or variants and update their selling prices.")

    products = get_products()

    if products:
        categories = sorted(set(product[2] for product in products))

        selected_category = st.selectbox(
            "1. Select Category",
            categories,
            key="price_category"
        )

        category_products = [
            product for product in products
            if product[2] == selected_category
        ]

        product_options = {
            (f"{product[1]} - {product[3]}" if product[3] else product[1]): product[0]
            for product in category_products
        }

        selected_product = st.selectbox(
            "2. Select Product / Brand",
            list(product_options.keys()),
            key="price_product"
        )
        selected_product_id = product_options[selected_product]

        st.divider()
        st.subheader("Add New Variant")

        with st.form("variant_form", clear_on_submit=True):
            variant_name = st.text_input(
                "3. Variant / Size",
                placeholder="Example: 250 ml, 500 ml, 1/2 Litre"
            )
            price = st.number_input(
                "Selling Price (₹)",
                min_value=0.01,
                value=10.0,
                step=1.0
            )

            submitted = st.form_submit_button(
                "Save Variant",
                use_container_width=True
            )

            if submitted:
                if not variant_name.strip():
                    st.error("Please enter a variant.")
                else:
                    success, message = add_variant(
                        selected_product_id,
                        variant_name.strip(),
                        price
                    )
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

        st.divider()
        st.subheader("Update Existing Price")

        variants = get_variants(selected_product_id)

        if variants:
            variant_options = {
                f"{variant[1]} - ₹{variant[2]:.2f}": variant[0]
                for variant in variants
            }

            selected_variant = st.selectbox(
                "Select Variant",
                list(variant_options.keys()),
                key="price_variant"
            )
            selected_variant_id = variant_options[selected_variant]

            current_price = next(
                variant[2] for variant in variants
                if variant[0] == selected_variant_id
            )

            st.info(f"Current Price: ₹{current_price:.2f}")

            new_price = st.number_input(
                "Enter New Selling Price (₹)",
                min_value=0.01,
                value=float(current_price),
                step=1.0,
                key=f"updated_price_{selected_variant_id}"
            )

            if st.button("Update Price", use_container_width=True):
                success, message = update_variant_price(
                    selected_variant_id,
                    new_price
                )
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
        else:
            st.info("No variants available. Add your first variant.")
    else:
        st.info("No products available. Add a product before managing prices.")
