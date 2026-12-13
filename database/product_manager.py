import sqlite3
from database.db import get_connection


# 1. Add a new product
def add_product(product_name, category="General", brand=""):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO products (product_name, category, brand)
            VALUES (?, ?, ?)
            """,
            (product_name.strip(), category.strip(), brand.strip())
        )

        connection.commit()
        return True, "Product added successfully!"

    except sqlite3.IntegrityError:
        return False, (
            "This product with the same category and brand "
            "already exists. Please check View Products."
        )

    except Exception as error:
        return False, f"Unable to add product: {error}"

    finally:
        connection.close()


# 2. Add product variant and price
def add_variant(product_id, variant_name, price):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO product_variants
            (product_id, variant_name, price)
            VALUES (?, ?, ?)
            """,
            (product_id, variant_name.strip(), price)
        )

        connection.commit()
        return True, "Variant added successfully!"

    except sqlite3.IntegrityError:
        return False, (
            "This variant already exists for the selected product. "
            "Use Update Existing Price to change its price."
        )

    except Exception as error:
        return False, f"Unable to add variant: {error}"

    finally:
        connection.close()


# 3. Get all active products
def get_products():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT product_id, product_name, category, brand
            FROM products
            WHERE is_active = 1
            ORDER BY category, product_name
            """
        )

        return cursor.fetchall()

    finally:
        connection.close()


# 4. Get available categories
def get_categories():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT DISTINCT category
            FROM products
            WHERE is_active = 1
            ORDER BY category
            """
        )

        return [row[0] for row in cursor.fetchall()]

    finally:
        connection.close()


# 5. Get products by category
def get_products_by_category(category):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT product_id, product_name, brand
            FROM products
            WHERE category = ? AND is_active = 1
            ORDER BY product_name
            """,
            (category,)
        )

        return cursor.fetchall()

    finally:
        connection.close()


# 6. Get variants of a selected product
def get_variants(product_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT variant_id, variant_name, price
            FROM product_variants
            WHERE product_id = ? AND is_active = 1
            ORDER BY variant_name
            """,
            (product_id,)
        )

        return cursor.fetchall()

    finally:
        connection.close()


# 7. Update product price
def update_variant_price(variant_id, new_price):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE product_variants
            SET price = ?
            WHERE variant_id = ?
            """,
            (new_price, variant_id)
        )

        if cursor.rowcount == 0:
            return False, "Variant not found."

        connection.commit()
        return True, "Price updated successfully!"

    except Exception as error:
        return False, f"Unable to update price: {error}"

    finally:
        connection.close()


# 8. Deactivate a product
def deactivate_product(product_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE products
            SET is_active = 0
            WHERE product_id = ?
            """,
            (product_id,)
        )

        connection.commit()
        return True, "Product deactivated successfully!"

    except Exception as error:
        return False, f"Unable to deactivate product: {error}"

    finally:
        connection.close()