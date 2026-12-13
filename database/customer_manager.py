from database.db import get_connection


# ==========================================
# 1. ADD NEW CUSTOMER
# ==========================================

def add_customer(customer_name, whatsapp_number=""):

    if not customer_name or not customer_name.strip():
        return False, "Customer name is required."

    customer_name = customer_name.strip()
    whatsapp_number = whatsapp_number.strip()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO customers
            (customer_name, whatsapp_number)
            VALUES (?, ?)
            """,
            (customer_name, whatsapp_number)
        )

        connection.commit()

        return True, "Customer added successfully!"

    except Exception as error:
        connection.rollback()
        return False, f"Unable to add customer: {error}"

    finally:
        connection.close()


# ==========================================
# 2. GET ALL CUSTOMERS
# ==========================================

def get_customers():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM customers
            ORDER BY customer_name
            """
        )

        return cursor.fetchall()

    except Exception as error:
        print(f"Unable to get customers: {error}")
        return []

    finally:
        connection.close()


# ==========================================
# 3. SEARCH CUSTOMERS
# ==========================================

def search_customers(search_text):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        search_value = f"%{search_text.strip()}%"

        cursor.execute(
            """
            SELECT *
            FROM customers
            WHERE customer_name LIKE ?
               OR whatsapp_number LIKE ?
            ORDER BY customer_name
            """,
            (search_value, search_value)
        )

        return cursor.fetchall()

    except Exception as error:
        print(f"Unable to search customers: {error}")
        return []

    finally:
        connection.close()


# ==========================================
# 4. UPDATE CUSTOMER
# ==========================================

def update_customer(customer_id, customer_name, whatsapp_number=""):

    if not customer_name or not customer_name.strip():
        return False, "Customer name is required."

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE customers
            SET customer_name = ?,
                whatsapp_number = ?
            WHERE customer_id = ?
            """,
            (
                customer_name.strip(),
                whatsapp_number.strip(),
                customer_id
            )
        )

        if cursor.rowcount == 0:
            return False, "Customer not found."

        connection.commit()

        return True, "Customer updated successfully!"

    except Exception as error:
        connection.rollback()
        return False, f"Unable to update customer: {error}"

    finally:
        connection.close()


# ==========================================
# 5. DEACTIVATE CUSTOMER
# ==========================================

def deactivate_customer(customer_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE customers
            SET is_active = 0
            WHERE customer_id = ?
            """,
            (customer_id,)
        )

        if cursor.rowcount == 0:
            return False, "Customer not found."

        connection.commit()

        return True, "Customer deactivated successfully!"

    except Exception as error:
        connection.rollback()
        return False, f"Unable to deactivate customer: {error}"

    finally:
        connection.close()