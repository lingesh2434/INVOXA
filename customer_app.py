import streamlit as st

from database.db import create_tables
from database.customer_manager import (
    add_customer,
    get_customers,
    search_customers,
    update_customer,
    deactivate_customer
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Mohan Coolbar - Customer Management",
    page_icon="👥",
    layout="wide"
)

create_tables()

st.title("👥 Mohan Coolbar")
st.subheader("Customer Management System")

st.caption(
    "Register customers, manage contact details and search customer records."
)

st.divider()


# ==========================================
# THREE TABS
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "➕ Add Customer",
    "📋 View Customers",
    "🔍 Search & Manage"
])


# ==========================================
# TAB 1 - ADD CUSTOMER
# ==========================================

with tab1:

    st.header("Register New Customer")

    with st.form("add_customer_form"):

        customer_name = st.text_input(
            "Customer Name",
            placeholder="Enter customer name"
        )

        whatsapp_number = st.text_input(
            "WhatsApp Number",
            placeholder="Enter 10-digit mobile number"
        )

        submitted = st.form_submit_button(
            "Save Customer",
            use_container_width=True
        )

        if submitted:

            if not customer_name.strip():
                st.error("Please enter the customer name.")

            elif whatsapp_number and not whatsapp_number.replace("+", "").replace(" ", "").isdigit():
                st.error("Please enter a valid WhatsApp number.")

            else:

                success, message = add_customer(
                    customer_name,
                    whatsapp_number
                )

                if success:
                    st.success(message)
                    st.rerun()

                else:
                    st.error(message)


# ==========================================
# TAB 2 - VIEW CUSTOMERS
# ==========================================

with tab2:

    st.header("Registered Customers")

    customers = get_customers()

    if customers:

        st.metric(
            "Total Active Customers",
            len(customers)
        )

        st.divider()

        st.dataframe(
            [
                {
                    "Customer ID": customer[0],
                    "Customer Name": customer[1],
                    "WhatsApp Number": customer[2] or "Not provided",
                    "Registered On": customer[3]
                }
                for customer in customers
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No customers registered yet. Add your first customer!")


# ==========================================
# TAB 3 - SEARCH AND MANAGE
# ==========================================

with tab3:

    st.header("Search Customers")

    search_text = st.text_input(
        "Search by Name or WhatsApp Number",
        placeholder="Enter customer name or mobile number"
    )

    if search_text.strip():

        results = search_customers(search_text)

    else:

        results = get_customers()

    if results:

        st.write(f"Customers found: {len(results)}")

        customer_options = {
            f"{customer[1]} | {customer[2] or 'No number'} | ID: {customer[0]}": customer[0]
            for customer in results
        }

        selected_customer = st.selectbox(
            "Select Customer",
            list(customer_options.keys())
        )

        selected_customer_id = customer_options[selected_customer]

        customer_data = next(
            customer
            for customer in results
            if customer[0] == selected_customer_id
        )

        st.divider()

        st.subheader("Edit Customer Details")

        with st.form("edit_customer_form"):

            updated_name = st.text_input(
                "Customer Name",
                value=customer_data[1]
            )

            updated_number = st.text_input(
                "WhatsApp Number",
                value=customer_data[2] or ""
            )

            update_submitted = st.form_submit_button(
                "Update Customer",
                use_container_width=True
            )

            if update_submitted:

                if updated_number and not updated_number.replace("+", "").replace(" ", "").isdigit():
                    st.error("Please enter a valid WhatsApp number.")

                else:

                    success, message = update_customer(
                        selected_customer_id,
                        updated_name,
                        updated_number
                    )

                    if success:
                        st.success(message)
                        st.rerun()

                    else:
                        st.error(message)

        st.divider()

        st.subheader("Deactivate Customer")

        st.warning(
            "Deactivated customers will no longer appear in the active customer list."
        )

        if st.button(
            "Deactivate Selected Customer",
            use_container_width=True
        ):

            success, message = deactivate_customer(
                selected_customer_id
            )

            if success:
                st.success(message)
                st.rerun()

            else:
                st.error(message)

    else:

        st.info("No matching customers found.")