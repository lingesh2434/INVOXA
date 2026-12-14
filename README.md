# INVOXA
### Smart Retail Billing & Management System

A Python-based retail billing and management application built with **Streamlit** and **SQLite**.

INVOXA helps small businesses manage customers, products, monthly billing, and billing records through a simple, modern interface.

---

## Overview

INVOXA is designed to simplify everyday retail billing operations. It provides a centralised application for managing customer information, product details, generating bills, and viewing previous billing records.

The application features a minimal dark interface and supports Tamil text in generated PDF bills.

## Features

### 1. Dashboard
- View active customer and product counts.
- Monitor total bills and recorded revenue.
- View product category information.
- Access recent billing activity.

### 2. Billing Management
- Create monthly customer bills.
- Select registered customers.
- Add products and their variants.
- Calculate item and bill totals automatically.
- Support multiple bill sections.
- Generate downloadable PDF bills.

### 3. Customer Management
- Register new customers.
- View and search customer records.
- Edit customer information.
- Deactivate customers.

### 4. Product Management
- Add and manage products.
- Organise products by category.
- Manage brands and product types.
- Configure product variants and prices.

### 5. Bill History
- View previously generated bills.
- Search and filter billing records.
- View individual bill details.
- Download previous bills as PDFs.

### 6. Business Profile & Settings
- Configure business name.
- Add primary and alternate phone numbers.
- Add an optional business address.
- Display business information on customer bills.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | User interface |
| SQLite | Local database |
| Pandas | Data handling |
| FPDF | PDF bill generation |
| Altair | Dashboard charts |
| Noto Sans Fonts | Tamil and text rendering |

---

## Project Structure

```text
INVOXA/
│
├── .streamlit/
│   └── config.toml
│
├── database/
│   ├── __init__.py
│   ├── db.py
│   ├── billing_manager.py
│   ├── customer_manager.py
│   └── product_manager.py
│
├── Fonts/
│
├── pages/
│   ├── 1_Billing_Management.py
│   ├── 2_Customer_Management.py
│   ├── 3_Product_Management.py
│   ├── 4_Bill_History.py
│   └── 5_Business_Profile.py
│
├── app.py
├── navigation.py
├── customer_app.py
├── products.py
├── README.md
└── .gitignore
```

---

## Installation Guide

### Prerequisites

- Python 3.10 or later
- Git
- Visual Studio Code (recommended)

### Step 1 — Clone the Repository

```bash
git clone https://github.com/lingesh2434/INVOXA.git
```

### Step 2 — Open the Project Folder

```bash
cd INVOXA
```

### Step 3 — Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 4 — Install Dependencies

```bash
pip install streamlit pandas altair fpdf2
```

### Step 5 — Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

---

## Database Information

INVOXA uses SQLite for local data storage.

- The database is initialised when the application starts.
- A fresh installation starts without existing customer, product, or billing records.
- Users can configure their own business information.
- Local database files and private business records are excluded from Git tracking.

**Important:** The application stores data locally. Back up your database file regularly to protect business records.

---

## User Interface

### 1. Dashboard
Provides a quick overview of business activity, including customers, products, bills, and revenue.

![INVOXA Dashboard](Screenshots/Dashboard.png)

### 2. Billing Management
Create customer bills, add products, calculate totals, and generate PDF invoices.

![Billing Management](Screenshots/Billing%20Management.png)

### 3. Customer Management
Register customers and manage their contact information.

![Customer Management](Screenshots/Customer%20management.png)

### 4. Product Management
Manage products, categories, brands, variants, and prices.

![Product Management](Screenshots/Product%20management.png)

### 5. Bill History
View previous bills and access downloadable PDF invoices.

![Bill History](Screenshots/Bill%20History.png)

### 6. Business Profile & Settings
Configure your business name, phone numbers, and optional address for customer invoices.

![Business Profile & Settings](Screenshots/Business%20Profile%20%26%20Settings.png)
---

## Future Enhancements

Potential improvements include:

- Business analytics and advanced reports.
- Database backup and restore.
- WhatsApp bill sharing.
- Additional business management tools.

---

## Author

**Lingesh M**

GitHub: [@lingesh2434](https://github.com/lingesh2434)

---

## License

This project is available as an open-source project. Licensing terms can be added as the project evolves.