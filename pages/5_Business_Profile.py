import streamlit as st

from navigation import render_navigation
from database.db import create_tables, get_connection


st.set_page_config(
    page_title="INVOXA | Business Profile & Settings",
    page_icon="⚙️",
    layout="wide"
)

create_tables()
render_navigation()

# Minimal Luxury Interface
st.markdown(
    """
    <style>
        .stApp { background: #050505; }
        [data-testid="stSidebar"] { background: #090909; }

        .profile-card {
            background: #111111;
            border: 1px solid #262626;
            border-radius: 12px;
            padding: 24px;
            margin-bottom: 18px;
        }

        .profile-heading {
            color: #F5F5F5;
            font-size: 19px;
            font-weight: 650;
            margin-bottom: 5px;
        }

        .profile-caption {
            color: #929292;
            font-size: 13px;
            margin-bottom: 18px;
        }

        div.stFormSubmitButton > button {
            background: #181818;
            color: #D5D5D5;
            border: 1px solid #3A3A3A;
            border-radius: 7px;
            padding: 9px 20px;
            font-weight: 500;
            box-shadow: none;
        }

        div.stFormSubmitButton > button:hover {
            background: #222222;
            color: #F0F0F0;
            border-color: #505050;
            box-shadow: none;
        }

        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea {
            background: #090909;
            color: #F5F5F5;
            border-color: #383838;
        }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("Business Profile & Settings")
st.caption("Enter the business details you want printed on customer bills.")
st.divider()

# Read the current profile.
connection = get_connection()
try:
    profile = connection.execute(
        """
        SELECT business_name, phone_number, alternate_phone, address
        FROM business_profile
        WHERE business_id = 1
        """
    ).fetchone()
finally:
    connection.close()

if profile is None:
    st.error("Business profile not found. Please run the database setup again.")
    st.stop()

business_name, phone_number, alternate_phone, address = profile

# Hide the old starter placeholder if it is still present.
if business_name == "Mohan Coolbar":
    business_name = ""

st.markdown(
    """
    <div class="profile-card">
        <div class="profile-heading">Business information</div>
        <div class="profile-caption">
            Business name and contact details are optional and can be changed later.
            Business address is optional.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

with st.form("business_profile_form"):
    updated_business_name = st.text_input(
        "Business Name",
        value=business_name or "",
        placeholder="Enter your business name"
    )

    col1, col2 = st.columns(2)

    with col1:
        updated_phone = st.text_input(
            "Primary Phone Number",
            value=phone_number or "",
            placeholder="Enter primary phone number"
        )

    with col2:
        updated_alternate_phone = st.text_input(
            "Alternate Phone Number",
            value=alternate_phone or "",
            placeholder="Enter alternate phone number"
        )

    updated_address = st.text_area(
        "Business Address (Optional)",
        value=address or "",
        placeholder="Enter your business address (optional)",
        height=110
    )

    save_profile = st.form_submit_button("Save Changes")

if save_profile:
    connection = get_connection()
    try:
        cursor = connection.cursor()

        # UPSERT ensures the single profile row exists before saving.
        cursor.execute(
            """
            INSERT INTO business_profile
                (business_id, business_name, phone_number, alternate_phone, address)
            VALUES (1, ?, ?, ?, ?)
            ON CONFLICT(business_id) DO UPDATE SET
                business_name = excluded.business_name,
                phone_number = excluded.phone_number,
                alternate_phone = excluded.alternate_phone,
                address = excluded.address
            """,
            (
                updated_business_name.strip(),
                updated_phone.strip(),
                updated_alternate_phone.strip(),
                updated_address.strip()
            )
        )

        connection.commit()
        st.success("Business profile saved successfully!")
        st.caption("Your saved details will be used when generating new customer PDF bills.")

    except Exception as error:
        connection.rollback()
        st.error(f"Could not save business profile: {error}")
    finally:
        connection.close()
