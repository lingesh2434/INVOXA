import streamlit as st

from database.db import create_tables
from database.product_manager import (
    add_product,
    add_variant,
    get_products,
    get_variants,
    update_variant_price,
    deactivate_product
)

st.set_page_config(
    page_title="Mohan Coolbar - Product Management",
    page_icon="🛒",
    layout="wide"
)

# Create database tables
create_tables()

st.title("🛒 Mohan Coolbar")
st.subheader("Product Management System")

st.caption("Manage categories, products, brands, variants and prices.")

st.divider()

tab1, tab2, tab3 = st.tabs([
    "➕ Add Product",
    "📦 View Products",
    "💰 Manage Prices"
])


# ==========================================
# TAB 1 - ADD PRODUCT
# ==========================================

with tab1:

    st.header("Add New Product")

    with st.form("product_form"):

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
# TAB 2 - VIEW PRODUCTS
# ==========================================

with tab2:

    st.header("Available Products")

    products = get_products()

    if products:

        categories = sorted(
            set(product[2] for product in products)
        )

        selected_category = st.selectbox(
            "Filter by Category",
            ["All Categories"] + categories
        )

        if selected_category == "All Categories":
            filtered_products = products
        else:
            filtered_products = [
                product for product in products
                if product[2] == selected_category
            ]

        st.write(f"Total Products: {len(filtered_products)}")

        for product in filtered_products:

            product_id, name, category, brand = product

            display_name = (
                f"{name} - {brand}"
                if brand else name
            )

            with st.expander(
                f"{display_name} | {category}"
            ):

                st.write(f"Product ID: {product_id}")
                st.write(f"Product: {name}")
                st.write(f"Category: {category}")
                st.write(f"Brand / Type: {brand or 'Not specified'}")

                variants = get_variants(product_id)

                if variants:

                    st.write("Available Variants")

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
                    key=f"deactivate_{product_id}"
                ):

                    success, message = deactivate_product(product_id)

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

    else:

        st.info("No products available. Add your first product!")


# ==========================================
# TAB 3 - MANAGE PRICES
# ==========================================

with tab3:

    st.header("Manage Product Variants & Prices")

    products = get_products()

    if products:

        # STEP 1 - CATEGORY

        categories = sorted(
            set(product[2] for product in products)
        )

        selected_category = st.selectbox(
            "1. Select Category",
            categories
        )

        # STEP 2 - PRODUCT AND BRAND

        category_products = [
            product for product in products
            if product[2] == selected_category
        ]

        product_options = {
            (
                f"{product[1]} - {product[3]}"
                if product[3] else product[1]
            ): product[0]
            for product in category_products
        }

        selected_product = st.selectbox(
            "2. Select Product / Brand",
            list(product_options.keys())
        )

        selected_product_id = product_options[selected_product]

        st.divider()

        # STEP 3 - ADD VARIANT

        st.subheader("Add New Variant")

        with st.form("variant_form"):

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

                # STEP 4 - UPDATE PRICE

        st.subheader("Update Existing Price")

        variants = get_variants(selected_product_id)

        if variants:

            variant_options = {
                f"{variant[1]} - ₹{variant[2]:.2f}": variant[0]
                for variant in variants
            }

            selected_variant = st.selectbox(
                "Select Variant",
                list(variant_options.keys())
            )

            selected_variant_id = variant_options[selected_variant]

            # Find the current price of the selected variant
            current_price = next(
                variant[2]
                for variant in variants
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

            if st.button(
                "Update Price",
                use_container_width=True
            ):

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