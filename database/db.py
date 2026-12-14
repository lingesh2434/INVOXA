import sqlite3
import os

# Database location
DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "mohan_coolbar.db"
)


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    # Foreign keys are disabled during the schema migration.
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("PRAGMA foreign_keys = OFF")
        connection.execute("BEGIN")

        # Products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                category TEXT,
                brand TEXT DEFAULT '',
                is_active INTEGER DEFAULT 1,
                UNIQUE(product_name, category, brand)
            )
        """)

        # Check the existing products table structure.
        cursor.execute("""
            SELECT sql
            FROM sqlite_master
            WHERE type = 'table' AND name = 'products'
        """)

        table_row = cursor.fetchone()
        table_sql = table_row[0] if table_row else ""

        # Remove the old single-column UNIQUE restriction, if present.
        if "product_name TEXT NOT NULL UNIQUE" in table_sql:

            cursor.execute("""
                CREATE TABLE products_new (
                    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_name TEXT NOT NULL,
                    category TEXT,
                    brand TEXT DEFAULT '',
                    is_active INTEGER DEFAULT 1,
                    UNIQUE(product_name, category, brand)
                )
            """)

            cursor.execute("PRAGMA table_info(products)")
            columns = [column[1] for column in cursor.fetchall()]

            if "brand" in columns:
                cursor.execute("""
                    INSERT INTO products_new
                    (product_id, product_name, category, brand, is_active)
                    SELECT
                        product_id,
                        product_name,
                        category,
                        brand,
                        is_active
                    FROM products
                """)
            else:
                cursor.execute("""
                    INSERT INTO products_new
                    (product_id, product_name, category, is_active)
                    SELECT
                        product_id,
                        product_name,
                        category,
                        is_active
                    FROM products
                """)

            cursor.execute("DROP TABLE products")
            cursor.execute(
                "ALTER TABLE products_new RENAME TO products"
            )

        # Product variants table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_variants (
                variant_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                variant_name TEXT NOT NULL,
                price REAL NOT NULL,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (product_id)
                    REFERENCES products(product_id),
                UNIQUE(product_id, variant_name)
            )
        """)

        # Customers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                whatsapp_number TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active INTEGER DEFAULT 1
            )
        """)

        # Customer billing history
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                whatsapp_number TEXT DEFAULT '',
                billing_month TEXT NOT NULL,
                billing_year INTEGER NOT NULL,
                monthly_total REAL NOT NULL DEFAULT 0,
                previous_balance REAL NOT NULL DEFAULT 0,
                grand_total REAL NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id)
            )
        """)

        # Individual items belonging to each bill
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bill_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                bill_id INTEGER NOT NULL,
                section_name TEXT DEFAULT 'Section 1',
                item_name TEXT NOT NULL,
                days TEXT,
                quantity REAL NOT NULL DEFAULT 0,
                price REAL NOT NULL DEFAULT 0,
                total REAL NOT NULL DEFAULT 0,
                FOREIGN KEY (bill_id)
                    REFERENCES bills(bill_id)
                    ON DELETE CASCADE
            )
        """)

        # Business profile table
        # All business details are blank by default.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS business_profile (
                business_id INTEGER PRIMARY KEY CHECK (business_id = 1),
                business_name TEXT NOT NULL DEFAULT '',
                phone_number TEXT DEFAULT '',
                alternate_phone TEXT DEFAULT '',
                address TEXT DEFAULT ''
            )
        """)

        # Create a blank business profile only if one does not exist.
        # Existing business profile information is preserved.
        cursor.execute("""
            INSERT OR IGNORE INTO business_profile
            (
                business_id,
                business_name,
                phone_number,
                alternate_phone,
                address
            )
            VALUES (1, '', '', '', '')
        """)

        connection.commit()

        # Check foreign key integrity.
        cursor.execute("PRAGMA foreign_key_check")
        errors = cursor.fetchall()

        if errors:
            raise Exception(f"Foreign key errors: {errors}")

        print("Database initialized successfully!")
        print("Multiple brands/types are supported.")
        print("Blank business profile is ready.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    create_tables()