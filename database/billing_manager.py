from database.db import get_connection


# 1. SAVE A BILL AND ITS ITEMS
def save_bill(
    customer_id,
    customer_name,
    whatsapp_number,
    billing_month,
    billing_year,
    monthly_total,
    previous_balance,
    grand_total,
    items
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO bills (
                customer_id,
                customer_name,
                whatsapp_number,
                billing_month,
                billing_year,
                monthly_total,
                previous_balance,
                grand_total
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            customer_id,
            customer_name,
            whatsapp_number,
            billing_month,
            billing_year,
            monthly_total,
            previous_balance,
            grand_total
        ))

        bill_id = cursor.lastrowid

        for item in items:
            cursor.execute("""
                INSERT INTO bill_items (
                    bill_id,
                    section_name,
                    item_name,
                    days,
                    quantity,
                    price,
                    total
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                bill_id,
                item.get("section_name", "Section 1"),
                item["item_name"],
                str(item.get("days", "")),
                item.get("quantity", 0),
                item.get("price", 0),
                item.get("total", 0)
            ))

        connection.commit()

        return True, "Bill saved successfully!", bill_id

    except Exception as error:
        connection.rollback()
        return False, f"Unable to save bill: {error}", None

    finally:
        connection.close()


# 2. GET ALL BILLS FOR A CUSTOMER
def get_customer_bills(customer_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM bills
            WHERE customer_id = ?
            ORDER BY billing_year DESC, bill_id DESC
        """, (customer_id,))

        return cursor.fetchall()

    except Exception as error:
        print(f"Unable to retrieve bills: {error}")
        return []

    finally:
        connection.close()


# 3. GET ONE BILL WITH ITS ITEMS
def get_bill_details(bill_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM bills
            WHERE bill_id = ?
        """, (bill_id,))

        bill = cursor.fetchone()

        if not bill:
            return None, []

        cursor.execute("""
            SELECT *
            FROM bill_items
            WHERE bill_id = ?
            ORDER BY item_id
        """, (bill_id,))

        items = cursor.fetchall()

        return bill, items

    except Exception as error:
        print(f"Unable to retrieve bill details: {error}")
        return None, []

    finally:
        connection.close()