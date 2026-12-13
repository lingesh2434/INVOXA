import streamlit as st

st.set_page_config(
    page_title="INVOXA - Customer Management",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

from navigation import render_navigation
from database.db import create_tables
from database.customer_manager import (
    add_customer, get_customers, search_customers,
    update_customer, deactivate_customer
)

render_navigation()
create_tables()

st.markdown("""
<style>
:root {
    --bg:#050505; --sidebar:#090909; --card:#111111;
    --border:#262626; --accent:#BFC3C9;
    --text:#F5F5F5; --muted:#929292;
}
.stApp {background:var(--bg);color:var(--text);}
.main .block-container {max-width:1500px;padding:2.2rem 3rem 3rem;}
[data-testid="stSidebar"],[data-testid="stSidebar"] > div {
    background:var(--sidebar);border-right:1px solid var(--border);
}
h1,h2,h3,h4,h5,h6 {color:var(--text)!important;font-weight:600!important;letter-spacing:-.35px;}
p,label,.stMarkdown,[data-testid="stWidgetLabel"] {color:var(--text);}
.stCaption,[data-testid="stCaptionContainer"] {color:var(--muted)!important;}
.page-hero {background:var(--card);border:1px solid var(--border);border-radius:16px;padding:30px 34px;margin:4px 0 30px;}
.page-hero-title {color:var(--text);font-size:32px;font-weight:600;letter-spacing:-.7px;margin:0 0 10px;}
.page-hero-subtitle {color:var(--muted);font-size:14px;margin:0;}
.stTextInput input,.stNumberInput input,.stDateInput input,.stTextArea textarea {
    background:#0D0D0D!important;color:var(--text)!important;border:1px solid var(--border)!important;border-radius:8px!important;
}
.stTextInput input:focus,.stNumberInput input:focus,.stTextArea textarea:focus {
    border-color:var(--accent)!important;box-shadow:0 0 0 1px var(--accent)!important;
}
[data-baseweb="select"] > div {background:#0D0D0D!important;border:1px solid var(--border)!important;color:var(--text)!important;border-radius:8px!important;}
[data-baseweb="popover"],[data-baseweb="menu"] {background:#111!important;}
.stButton button,.stFormSubmitButton button {
    background:var(--accent)!important;color:#050505!important;border:1px solid var(--accent)!important;border-radius:8px!important;font-weight:600!important;min-height:42px;
}
.stButton button:hover,.stFormSubmitButton button:hover {background:#D7DADF!important;border-color:#D7DADF!important;color:#050505!important;}
.stDownloadButton button {background:transparent!important;color:var(--accent)!important;border:1px solid var(--accent)!important;border-radius:8px!important;}
[data-testid="stMetric"] {background:var(--card);padding:20px 22px;border:1px solid var(--border);border-radius:12px;}
[data-testid="stMetricLabel"] {color:var(--muted)!important;}
[data-testid="stMetricValue"] {color:var(--text)!important;}
.stTabs [data-baseweb="tab-list"] {gap:8px;border-bottom:1px solid var(--border);}
.stTabs [data-baseweb="tab"] {color:var(--muted);background:transparent;border-radius:7px 7px 0 0;}
.stTabs [aria-selected="true"] {color:var(--accent)!important;border-bottom:2px solid var(--accent)!important;}
[data-testid="stForm"],[data-testid="stExpander"],[data-testid="stVerticalBlockBorderWrapper"] > div {
    border-color:var(--border)!important;border-radius:10px!important;
}
[data-testid="stDataFrame"],[data-testid="stTable"] {background:var(--card);border:1px solid var(--border);border-radius:10px;}
[data-testid="stAlert"] {background:#101010;border:1px solid var(--border);border-radius:9px;}
hr {border-color:var(--border)!important;}
[data-testid="stSidebar"] .stCaption,[data-testid="stSidebar"] small {color:var(--muted)!important;}
[data-testid="stSidebar"] a {color:var(--text)!important;}
[data-testid="stSidebar"] a:hover {color:var(--accent)!important;}

/* Save Customer: restrained charcoal styling */
.st-key-save_customer_button button {
    background:#181818 !important;
    color:#E0E0E0 !important;
    border:1px solid #444444 !important;
    border-radius:8px !important;
    font-weight:600 !important;
    min-height:42px !important;
    transition:background 0.18s ease, border-color 0.18s ease;
}
.st-key-save_customer_button button:hover {
    background:#292929 !important;
    color:#F5F5F5 !important;
    border-color:#666666 !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="page-hero">
  <div class="page-hero-title">Customer Management</div>
  <p class="page-hero-subtitle">Register customers, manage contact details and search customer records.</p>
</div>
""", unsafe_allow_html=True)

customers = get_customers()
st.markdown('<div style="color:#BFC3C9;font-size:12px;font-weight:600;letter-spacing:2px;margin-bottom:16px;">CUSTOMER OVERVIEW</div>', unsafe_allow_html=True)

metric_col1, metric_col2 = st.columns(2)
with metric_col1:
    st.metric("ACTIVE CUSTOMERS", len(customers))
with metric_col2:
    with_number = sum(1 for customer in customers if len(customer) > 2 and customer[2])
    st.metric("CUSTOMERS WITH WHATSAPP", with_number)

st.markdown('<div style="color:#BFC3C9;font-size:12px;font-weight:600;letter-spacing:2px;margin:28px 0 12px;">CUSTOMER OPERATIONS</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["＋  Add Customer", "▤  View Customers", "⌕  Search & Manage"])

with tab1:
    st.header("Register New Customer")
    st.caption("Add a customer and their WhatsApp contact number.")
    with st.form("add_customer_form", clear_on_submit=True):
        customer_name = st.text_input("Customer Name", placeholder="Enter customer name")
        whatsapp_number = st.text_input("WhatsApp Number", placeholder="Enter mobile number")
        submitted = st.form_submit_button(
            "Save Customer",
            use_container_width=True,
            key="save_customer_button"
        )
        if submitted:
            if not customer_name.strip():
                st.error("Please enter the customer name.")
            elif whatsapp_number and not whatsapp_number.replace("+", "").replace(" ", "").isdigit():
                st.error("Please enter a valid WhatsApp number.")
            else:
                success, message = add_customer(customer_name.strip(), whatsapp_number.strip())
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

with tab2:
    st.header("Registered Customers")
    st.caption("Review the customers currently available for billing.")
    customers = get_customers()
    if customers:
        st.metric("Total Active Customers", len(customers))
        st.dataframe(
            [{"Customer ID": c[0], "Customer Name": c[1],
              "WhatsApp Number": c[2] or "Not provided", "Registered On": c[3]}
             for c in customers],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No customers registered yet. Add your first customer.")

with tab3:
    st.header("Search Customers")
    st.caption("Find a customer by name or WhatsApp number, then update or deactivate the record.")
    search_text = st.text_input("Search by Name or WhatsApp Number", placeholder="Enter customer name or mobile number")
    results = search_customers(search_text) if search_text.strip() else get_customers()

    if results:
        st.write(f"Customers found: {len(results)}")
        options = {
            f"{c[1]} | {c[2] or 'No number'} | ID: {c[0]}": c[0]
            for c in results
        }
        selected_label = st.selectbox("Select Customer", list(options.keys()))
        selected_id = options[selected_label]
        customer_data = next(c for c in results if c[0] == selected_id)

        st.divider()
        st.subheader("Edit Customer Details")
        with st.form("edit_customer_form"):
            updated_name = st.text_input("Customer Name", value=customer_data[1])
            updated_number = st.text_input("WhatsApp Number", value=customer_data[2] or "")
            update_submitted = st.form_submit_button("Update Customer", use_container_width=True)
            if update_submitted:
                if not updated_name.strip():
                    st.error("Please enter the customer name.")
                elif updated_number and not updated_number.replace("+", "").replace(" ", "").isdigit():
                    st.error("Please enter a valid WhatsApp number.")
                else:
                    success, message = update_customer(selected_id, updated_name.strip(), updated_number.strip())
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

        st.divider()
        st.subheader("Deactivate Customer")
        st.warning("Deactivated customers will no longer appear in the active customer list.")
        if st.button("Deactivate Selected Customer", use_container_width=True):
            success, message = deactivate_customer(selected_id)
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)
    else:
        st.info("No matching customers found.")
