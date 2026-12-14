# INVOXA

<p align="center">
  <strong>Smart Retail Billing and Management System</strong>
  <br>
  Built with Python, Streamlit and SQLite.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Interface-Dark%20Theme-black" alt="Dark Theme">
  <img src="https://img.shields.io/badge/Status-Active-success" alt="Project Status">
</p>

---

## About the Project

**INVOXA** is a Python-based retail billing and management application designed to simplify everyday shop operations.

The application provides a centralized interface for managing customers, products, billing records, and business information.

It uses Streamlit for the user interface and SQLite for local data storage. It also supports PDF bill generation, including Tamil text rendering.

The goal of INVOXA is to make routine retail billing and record management simpler, more organized, and accessible.

---

## Key Features

### 1. Dashboard
- Overview of business activity.
- Active customer count.
- Active product count.
- Total bills generated.
- Total recorded revenue.
- Monthly revenue visualization.
- Recent billing activity.

### 2. Billing Management
- Create customer bills.
- Select registered customers.
- Add products from the product database.
- Enter billing items and quantities.
- Support billing sections.
- Calculate item totals and section totals.
- Calculate the grand total.
- Include previous balance information.
- Generate downloadable PDF bills.
- Support Tamil and English text in bills.

### 3. Customer Management
- Register new customers.
- View registered customers.
- Search customer records.
- Edit customer information.
- Deactivate customer records.

### 4. Product Management
- Add products.
- Organize products by category.
- Manage brand or product type.
- Add product variants.
- Set prices for product variants.
- View and manage product records.

### 5. Bill History
- View previously generated bills.
- Filter bills by customer.
- Filter by billing month and year.
- View individual bill details.
- Review purchased items.
- Download previous bills as PDF.
- Delete bill records.

### 6. Business Profile & Settings
- Configure business name.
- Set primary phone number.
- Set alternate phone number.
- Add an optional business address.
- Use saved business information in generated PDF bills.

---

## Screenshots

### Dashboard

The dashboard provides a quick overview of business performance and recent billing activity.

![INVOXA Dashboard](Screenshots/Dashboard.png)

### Billing Management

Create bills, manage billing items, and generate PDF invoices.

![Billing Management](Screenshots/Billing%20Management.png)

### Customer Management

Register, search, edit, and manage customer records.

![Customer Management](Screenshots/Customer%20management.png)

### Product Management

Manage product categories, brands, variants, and prices.

![Product Management](Screenshots/Product%20management.png)

### Bill History

Access previous bills, review billing details, and download PDF copies.

![Bill History](Screenshots/Bill%20History.png)

### Business Profile & Settings

Configure the business details displayed on customer bills.

![Business Profile and Settings](Screenshots/Business%20Profile%20%26%20Settings.png)

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web application interface |
| SQLite | Local database management |
| Pandas | Tabular data handling |
| Altair | Dashboard charts |
| FPDF | PDF bill generation |
| Noto Sans Fonts | Unicode and Tamil font rendering |
| Git & GitHub | Version control and source code hosting |

---

## Project Structure

```text
smart_shop_billing/
│
├── .streamlit/
│   └── config.toml
│
├── database/
│   ├── __init__.py
│   ├── db.py
│   ├── billing_manager.py
│   ├── customer_manager.py
│   ├── product_manager.py
│   └── mohan_coolbar.db
│
├── Fonts/
│   ├── NotoSans-Bold.ttf
│   ├── NotoSans-Regular.ttf
│   ├── NotoSansTamil-Regular.ttf
│   └── NotoSansTamilUI-Regular.ttf
│
├── pages/
│   ├── 1_Billing_Management.py
│   ├── 2_Customer_Management.py
│   ├── 3_Product_Management.py
│   ├── 4_Bill_History.py
│   └── 5_Business_Profile.py
│
├── Screenshots/
│   ├── Dashboard.png
│   ├── Billing Management.png
│   ├── Customer management.png
│   ├── Product management.png
│   ├── Bill History.png
│   └── Business Profile & Settings.png
│
├── app.py
├── navigation.py
├── customer_app.py
├── products.py
├── .gitignore
└── README.md
```

---

## Installation and Setup

Follow these steps to run INVOXA locally.

### 1. Clone the Repository

```bash
git clone https://github.com/lingesh2434/INVOXA.git
```

### 2. Navigate to the Project Directory

```bash
cd INVOXA
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install streamlit pandas altair fpdf2
```

If the project includes additional dependencies for Tamil PDF text shaping, install those as required by the application environment.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

---

## Database Information

INVOXA uses SQLite for local data storage.

The database manages the following records:

- Products
- Product variants
- Customers
- Bills
- Bill items
- Business profile information

### Database Initialization

- The database is initialized when the application starts.
- Missing database tables are created automatically.
- Existing customer, product, and billing records are not intentionally replaced during normal initialization.
- Business information can be configured through Business Profile & Settings.

**Important:** INVOXA stores business data locally. Back up the database file regularly to protect important records.

---

## User Interface

INVOXA follows a minimal dark interface design.

### Design Highlights

- Dark background.
- Charcoal interface elements.
- Subtle borders.
- Clear typography.
- Minimal visual distractions.
- Consistent navigation across application pages.

The interface is designed to keep everyday billing and management tasks straightforward.

---

## Future Enhancements

The following features may be considered for future versions:

- Payment management.
- Business performance reports.
- Database backup and restore functionality.
- WhatsApp bill sharing.
- Staff management.
- Multi-shop management.
- Additional business analytics.

These are planned enhancements and are not currently presented as implemented features.

---

## Important Notes

- INVOXA is designed as a locally operated application.
- The SQLite database stores business records on the local system.
- The business name and contact details displayed on PDF bills are configurable.
- The INVOXA software name is separate from the shop name displayed on customer bills.
- Keep regular backups of the database.

---

## Author

**Lingesh M**

GitHub: [@lingesh2434](https://github.com/lingesh2434)

Project Repository: [INVOXA](https://github.com/lingesh2434/INVOXA)

---

<p align="center">
  <strong>INVOXA</strong>
  <br>
  Intelligence. Beyond Expectations.
  <br><br>
  Built with Python and Streamlit.
</p>