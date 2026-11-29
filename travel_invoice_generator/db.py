# db.py
# MySQL database operations for Travel Invoice Generator

import mysql.connector
from mysql.connector import Error
from datetime import datetime, date
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME


class Database:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        """Establish connection to MySQL"""
        try:
            self.connection = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                port  = 3307
            )
            if self.connection.is_connected():
                print("Connected to MySQL database successfully")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            self.connection = None

    def get_cursor(self):
        if self.connection is None or not self.connection.is_connected():
            self.connect()
        return self.connection.cursor(dictionary=True)

    def commit(self):
        if self.connection:
            self.connection.commit()

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()

    # ==================== CUSTOMERS ====================
    def get_all_customers(self):
        cursor = self.get_cursor()
        cursor.execute("SELECT * FROM customers ORDER BY name")
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def get_customer_by_id(self, customer_id):
        cursor = self.get_cursor()
        cursor.execute("SELECT * FROM customers WHERE id = %s", (customer_id,))
        row = cursor.fetchone()
        cursor.close()
        return row

    def add_customer(self, name, email, phone, address):
        cursor = self.get_cursor()
        cursor.execute(
            "INSERT INTO customers (name, email, phone, address) VALUES (%s, %s, %s, %s)",
            (name, email, phone, address)
        )
        self.commit()
        last_id = cursor.lastrowid
        cursor.close()
        return last_id

    def update_customer(self, customer_id, name, email, phone, address):
        cursor = self.get_cursor()
        cursor.execute(
            "UPDATE customers SET name=%s, email=%s, phone=%s, address=%s WHERE id=%s",
            (name, email, phone, address, customer_id)
        )
        self.commit()
        cursor.close()

    def delete_customer(self, customer_id):
        cursor = self.get_cursor()
        cursor.execute("DELETE FROM customers WHERE id = %s", (customer_id,))
        self.commit()
        cursor.close()

    def search_customers(self, keyword):
        cursor = self.get_cursor()
        like = f"%{keyword}%"
        cursor.execute(
            "SELECT * FROM customers WHERE name LIKE %s OR email LIKE %s OR phone LIKE %s ORDER BY name",
            (like, like, like)
        )
        rows = cursor.fetchall()
        cursor.close()
        return rows

    # ==================== INVOICES ====================
    def generate_invoice_number(self):
        """Generate unique invoice number: INV-YYYYMMDD-XXX"""
        today = datetime.now().strftime("%Y%m%d")
        cursor = self.get_cursor()
        cursor.execute(
            "SELECT COUNT(*) as cnt FROM invoices WHERE invoice_number LIKE %s",
            (f"INV-{today}-%",)
        )
        count = cursor.fetchone()["cnt"]
        cursor.close()
        return f"INV-{today}-{count + 1:03d}"

    def create_invoice(self, customer_id, invoice_date, due_date, subtotal, tax_rate,
                       tax_amount, discount, total_amount, notes, items):
        """
        Create invoice + items in a transaction.
        items = list of dicts: [{'description': , 'quantity': , 'unit_price': , 'amount': }, ...]
        """
        cursor = self.get_cursor()
        try:
            inv_number = self.generate_invoice_number()
            cursor.execute(
                """INSERT INTO invoices 
                   (invoice_number, customer_id, invoice_date, due_date, subtotal, 
                    tax_rate, tax_amount, discount, total_amount, notes, status)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Unpaid')""",
                (inv_number, customer_id, invoice_date, due_date, subtotal,
                 tax_rate, tax_amount, discount, total_amount, notes)
            )
            invoice_id = cursor.lastrowid

            for item in items:
                cursor.execute(
                    """INSERT INTO invoice_items 
                       (invoice_id, description, quantity, unit_price, amount)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (invoice_id, item["description"], item["quantity"],
                     item["unit_price"], item["amount"])
                )
            self.commit()
            return invoice_id, inv_number
        except Error as e:
            self.connection.rollback()
            raise e
        finally:
            cursor.close()

    def get_all_invoices(self):
        cursor = self.get_cursor()
        cursor.execute("""
            SELECT i.*, c.name as customer_name, c.email as customer_email
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            ORDER BY i.created_at DESC
        """)
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def get_invoice_by_id(self, invoice_id):
        cursor = self.get_cursor()
        cursor.execute("""
            SELECT i.*, c.name as customer_name, c.email as customer_email,
                   c.phone as customer_phone, c.address as customer_address
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            WHERE i.id = %s
        """, (invoice_id,))
        inv = cursor.fetchone()
        if inv:
            cursor.execute(
                "SELECT * FROM invoice_items WHERE invoice_id = %s", (invoice_id,)
            )
            inv["items"] = cursor.fetchall()
        cursor.close()
        return inv

    def update_invoice_status(self, invoice_id, status):
        cursor = self.get_cursor()
        cursor.execute(
            "UPDATE invoices SET status = %s WHERE id = %s", (status, invoice_id)
        )
        self.commit()
        cursor.close()

    def delete_invoice(self, invoice_id):
        cursor = self.get_cursor()
        # Items deleted by CASCADE
        cursor.execute("DELETE FROM invoices WHERE id = %s", (invoice_id,))
        self.commit()
        cursor.close()

    # ==================== AGENCY SETTINGS ====================
    def get_agency_settings(self):
        cursor = self.get_cursor()
        cursor.execute("SELECT * FROM agency_settings WHERE id = 1")
        row = cursor.fetchone()
        cursor.close()
        return row

    def update_agency_settings(self, data: dict):
        cursor = self.get_cursor()
        cursor.execute("""
            UPDATE agency_settings SET
                agency_name = %s, address = %s, phone = %s, email = %s,
                gstin = %s, website = %s, bank_name = %s, account_no = %s, ifsc = %s
            WHERE id = 1
        """, (
            data.get("agency_name"), data.get("address"), data.get("phone"),
            data.get("email"), data.get("gstin"), data.get("website"),
            data.get("bank_name"), data.get("account_no"), data.get("ifsc")
        ))
        self.commit()
        cursor.close()
