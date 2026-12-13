import streamlit as st


def render_navigation():

    # BRANDING
    st.sidebar.markdown(
        """
        <h2 style="
            color: #BFC3C9;
            font-size: 21px;
            font-weight: 700;
            letter-spacing: 3px;
        ">
            INVOXA
        </h2>
        """,
        unsafe_allow_html=True
    )

    st.sidebar.caption("SMART RETAIL BILLING")
    st.sidebar.divider()

    # MAIN MENU
    st.sidebar.caption("MAIN MENU")

    st.sidebar.page_link(
        "app.py",
        label="Dashboard",
        icon="🏠"
    )

    st.sidebar.page_link(
        "pages/1_Billing_Management.py",
        label="Billing Management",
        icon="🧾"
    )

    st.sidebar.page_link(
        "pages/2_Customer_Management.py",
        label="Customer Management",
        icon="👥"
    )

    st.sidebar.page_link(
        "pages/3_Product_Management.py",
        label="Product Management",
        icon="📦"
    )

    st.sidebar.page_link(
        "pages/4_Bill_History.py",
        label="Bill History",
        icon="📋"
    )

    st.sidebar.page_link(
        "pages/5_Business_Profile.py",
        label="Business Profile & Settings",
        icon="⚙️"
    )

    # FOOTER
    st.sidebar.divider()
    st.sidebar.caption("INVOXA")
    st.sidebar.caption("VERSION 1.0")
    st.sidebar.caption("SMART RETAIL BILLING SYSTEM")
