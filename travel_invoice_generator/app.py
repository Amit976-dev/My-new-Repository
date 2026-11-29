# app.py
# Travel Invoice Generator - Tkinter GUI + MySQL + PDF + Gmail
# For Travel Agents

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import os
import sys

# Local modules
from config import (
    DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DEFAULT_TAX_RATE, PDF_OUTPUT_DIR,
    DEFAULT_SENDER_EMAIL, DEFAULT_SENDER_APP_PASSWORD
)
from db import Database
from pdf_invoice import generate_invoice_pdf
from email_utils import send_invoice_email


class TravelInvoiceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Travel Invoice Generator | ITVEDANT TRAVEL Agencies")
        self.root.geometry("1100x700")
        self.root.minsize(950, 600)

        # Colors
        self.bg = "#f0f4f8"
        self.primary = "#2b6cb0"
        self.accent = "#38a169"
        self.root.configure(bg=self.bg)

        # Database
        try:
            self.db = Database()
            if self.db.connection is None:
                messagebox.showerror("Database Error",
                    "Could not connect to MySQL.\n\n"
                    "1. Make sure MySQL is running\n"
                    "2. Update credentials in config.py\n"
                    "3. Run setup_database.sql first")
                self.root.destroy()
                return
        except Exception as e:
            messagebox.showerror("Error", f"Database connection failed:\n{e}")
            self.root.destroy()
            return

        self.agency = self.db.get_agency_settings() or {}
        self.current_items = []  # for create invoice
        self.selected_invoice_id = None

        self.setup_styles()
        self.create_widgets()
        self.load_customers_combo()
        self.refresh_customer_list()
        self.refresh_invoice_list()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=self.bg)
        style.configure("TNotebook.Tab", padding=[12, 6], font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("TButton", font=("Segoe UI", 9), padding=5)
        style.configure("Accent.TButton", background=self.accent, foreground="white")
        style.configure("Primary.TButton", background=self.primary, foreground="white")

    def create_widgets(self):
        # Header
        header = tk.Frame(self.root, bg=self.primary, height=55)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(header, text="✈  Travel Invoice Generator",
                 font=("Segoe UI", 16, "bold"), bg=self.primary, fg="white").pack(side=tk.LEFT, padx=20, pady=12)
        tk.Label(header, text=self.agency.get("agency_name", ""),
                 font=("Segoe UI", 10), bg=self.primary, fg="#bee3f8").pack(side=tk.RIGHT, padx=20)

        # Notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Tabs
        self.tab_create = ttk.Frame(self.notebook)
        self.tab_customers = ttk.Frame(self.notebook)
        self.tab_invoices = ttk.Frame(self.notebook)
        self.tab_settings = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_create, text="  Create Invoice  ")
        self.notebook.add(self.tab_customers, text="  Customers  ")
        self.notebook.add(self.tab_invoices, text="  All Invoices  ")
        self.notebook.add(self.tab_settings, text="  Agency Settings  ")

        self.build_create_tab()
        self.build_customers_tab()
        self.build_invoices_tab()
        self.build_settings_tab()

    # ============================================================
    # CREATE INVOICE TAB
    # ============================================================
    def build_create_tab(self):
        frame = self.tab_create
        # Left panel - form
        left = tk.Frame(frame, bg="white", relief=tk.RIDGE, bd=1)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5), pady=5)

        # Customer selection
        tk.Label(left, text="Customer *", font=("Segoe UI", 9, "bold"), bg="white").grid(row=0, column=0, sticky="w", padx=10, pady=(10, 2))
        self.customer_var = tk.StringVar()
        self.customer_combo = ttk.Combobox(left, textvariable=self.customer_var, state="readonly", width=40)
        self.customer_combo.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=2)

        tk.Button(left, text="+ New Customer", command=self.quick_add_customer,
                  bg="#edf2f7", relief=tk.FLAT, font=("Segoe UI", 8)).grid(row=1, column=2, padx=5)

        # Dates
        tk.Label(left, text="Invoice Date", font=("Segoe UI", 9, "bold"), bg="white").grid(row=2, column=0, sticky="w", padx=10, pady=(8, 2))
        self.inv_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(left, textvariable=self.inv_date_var, width=15).grid(row=3, column=0, sticky="w", padx=10)

        tk.Label(left, text="Due Date", font=("Segoe UI", 9, "bold"), bg="white").grid(row=2, column=1, sticky="w", padx=10, pady=(8, 2))
        self.due_date_var = tk.StringVar(value=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"))
        tk.Entry(left, textvariable=self.due_date_var, width=15).grid(row=3, column=1, sticky="w", padx=10)

        # Items section
        tk.Label(left, text="Add Travel Service / Item", font=("Segoe UI", 10, "bold"),
                 bg="white", fg=self.primary).grid(row=4, column=0, columnspan=3, sticky="w", padx=10, pady=(15, 5))

        # Item form
        item_frame = tk.Frame(left, bg="#f7fafc", relief=tk.GROOVE, bd=1)
        item_frame.grid(row=5, column=0, columnspan=3, sticky="ew", padx=10, pady=5)

        tk.Label(item_frame, text="Description (e.g. Flight BOM-DEL 15 Aug)", bg="#f7fafc",
                 font=("Segoe UI", 8)).grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.item_desc = tk.Entry(item_frame, width=45)
        self.item_desc.grid(row=1, column=0, columnspan=3, sticky="ew", padx=5, pady=2)

        tk.Label(item_frame, text="Qty", bg="#f7fafc", font=("Segoe UI", 8)).grid(row=2, column=0, sticky="w", padx=5)
        self.item_qty = tk.Entry(item_frame, width=6)
        self.item_qty.insert(0, "1")
        self.item_qty.grid(row=3, column=0, sticky="w", padx=5, pady=2)

        tk.Label(item_frame, text="Unit Price (₹)", bg="#f7fafc", font=("Segoe UI", 8)).grid(row=2, column=1, sticky="w", padx=5)
        self.item_price = tk.Entry(item_frame, width=12)
        self.item_price.grid(row=3, column=1, sticky="w", padx=5, pady=2)

        tk.Button(item_frame, text="➕ Add Item", command=self.add_item_to_list,
                  bg=self.accent, fg="white", relief=tk.FLAT, font=("Segoe UI", 9, "bold")).grid(row=3, column=2, padx=10, pady=2)

        # Items treeview
        cols = ("desc", "qty", "price", "amount")
        self.items_tree = ttk.Treeview(left, columns=cols, show="headings", height=6)
        self.items_tree.heading("desc", text="Description")
        self.items_tree.heading("qty", text="Qty")
        self.items_tree.heading("price", text="Unit Price")
        self.items_tree.heading("amount", text="Amount")
        self.items_tree.column("desc", width=280)
        self.items_tree.column("qty", width=50, anchor="center")
        self.items_tree.column("price", width=90, anchor="e")
        self.items_tree.column("amount", width=90, anchor="e")
        self.items_tree.grid(row=6, column=0, columnspan=3, sticky="nsew", padx=10, pady=5)

        btn_frame = tk.Frame(left, bg="white")
        btn_frame.grid(row=7, column=0, columnspan=3, sticky="ew", padx=10)
        tk.Button(btn_frame, text="Remove Selected Item", command=self.remove_item,
                  bg="#fed7d7", relief=tk.FLAT).pack(side=tk.LEFT)

        # Totals & Notes
        right = tk.Frame(frame, bg="white", relief=tk.RIDGE, bd=1, width=280)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0), pady=5)
        right.pack_propagate(False)

        tk.Label(right, text="Invoice Summary", font=("Segoe UI", 11, "bold"),
                 bg="white", fg=self.primary).pack(pady=(15, 10))

        self.subtotal_var = tk.StringVar(value="₹ 0.00")
        self.tax_var = tk.StringVar(value="₹ 0.00")
        self.discount_var = tk.StringVar(value="0")
        self.total_var = tk.StringVar(value="₹ 0.00")

        def row(parent, label, var, editable=False):
            f = tk.Frame(parent, bg="white")
            f.pack(fill=tk.X, padx=15, pady=3)
            tk.Label(f, text=label, bg="white", font=("Segoe UI", 9)).pack(side=tk.LEFT)
            if editable:
                e = tk.Entry(f, textvariable=var, width=12, justify="right")
                e.pack(side=tk.RIGHT)
                e.bind("<KeyRelease>", lambda e: self.recalculate_totals())
            else:
                tk.Label(f, textvariable=var, bg="white", font=("Segoe UI", 9, "bold")).pack(side=tk.RIGHT)

        row(right, "Subtotal:", self.subtotal_var)
        row(right, "Discount (₹):", self.discount_var, editable=True)

        tax_f = tk.Frame(right, bg="white")
        tax_f.pack(fill=tk.X, padx=15, pady=3)
        tk.Label(tax_f, text="GST %:", bg="white", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.tax_rate_var = tk.StringVar(value=str(DEFAULT_TAX_RATE))
        tax_entry = tk.Entry(tax_f, textvariable=self.tax_rate_var, width=6, justify="right")
        tax_entry.pack(side=tk.LEFT, padx=5)
        tax_entry.bind("<KeyRelease>", lambda e: self.recalculate_totals())
        tk.Label(tax_f, textvariable=self.tax_var, bg="white", font=("Segoe UI", 9)).pack(side=tk.RIGHT)

        tk.Frame(right, bg="#e2e8f0", height=1).pack(fill=tk.X, padx=15, pady=8)
        row(right, "TOTAL:", self.total_var)

        tk.Label(right, text="Notes / Terms", font=("Segoe UI", 9, "bold"), bg="white").pack(anchor="w", padx=15, pady=(15, 2))
        self.notes_text = tk.Text(right, height=4, width=30, font=("Segoe UI", 9))
        self.notes_text.pack(padx=15, pady=2)
        self.notes_text.insert("1.0", "Payment due within 7 days.\nThank you for your business!")

        # Action buttons
        tk.Button(right, text="💾 Save & Generate PDF", command=self.save_and_generate,
                  bg=self.primary, fg="white", font=("Segoe UI", 10, "bold"),
                  relief=tk.FLAT, height=2).pack(fill=tk.X, padx=15, pady=(20, 8))

        tk.Button(right, text="📧 Save, PDF & Email to Customer", command=self.save_pdf_and_email,
                  bg=self.accent, fg="white", font=("Segoe UI", 10, "bold"),
                  relief=tk.FLAT, height=2).pack(fill=tk.X, padx=15, pady=5)

        tk.Button(right, text="Clear Form", command=self.clear_invoice_form,
                  bg="#e2e8f0", relief=tk.FLAT).pack(fill=tk.X, padx=15, pady=10)

        left.grid_rowconfigure(6, weight=1)
        left.grid_columnconfigure(0, weight=1)

    def load_customers_combo(self):
        customers = self.db.get_all_customers()
        values = [f"{c['id']} | {c['name']}" for c in customers]
        self.customer_combo["values"] = values
        if values:
            self.customer_combo.current(0)

    def quick_add_customer(self):
        # Simple popup
        popup = tk.Toplevel(self.root)
        popup.title("Add New Customer")
        popup.geometry("350x280")
        popup.transient(self.root)
        popup.grab_set()

        tk.Label(popup, text="Name *").pack(anchor="w", padx=15, pady=(15, 2))
        name_e = tk.Entry(popup, width=40)
        name_e.pack(padx=15)

        tk.Label(popup, text="Email").pack(anchor="w", padx=15, pady=(8, 2))
        email_e = tk.Entry(popup, width=40)
        email_e.pack(padx=15)

        tk.Label(popup, text="Phone").pack(anchor="w", padx=15, pady=(8, 2))
        phone_e = tk.Entry(popup, width=40)
        phone_e.pack(padx=15)

        tk.Label(popup, text="Address").pack(anchor="w", padx=15, pady=(8, 2))
        addr_e = tk.Entry(popup, width=40)
        addr_e.pack(padx=15)

        def save():
            name = name_e.get().strip()
            if not name:
                messagebox.showwarning("Required", "Name is required")
                return
            self.db.add_customer(name, email_e.get().strip(), phone_e.get().strip(), addr_e.get().strip())
            self.load_customers_combo()
            self.refresh_customer_list()
            # select the new one
            customers = self.db.get_all_customers()
            for c in customers:
                if c["name"] == name:
                    self.customer_var.set(f"{c['id']} | {c['name']}")
                    break
            popup.destroy()
            messagebox.showinfo("Success", "Customer added")

        tk.Button(popup, text="Save Customer", command=save, bg=self.primary, fg="white",
                  relief=tk.FLAT, font=("Segoe UI", 10)).pack(pady=15)

    def add_item_to_list(self):
        desc = self.item_desc.get().strip()
        if not desc:
            messagebox.showwarning("Missing", "Please enter item description")
            return
        try:
            qty = int(self.item_qty.get() or 1)
            price = float(self.item_price.get() or 0)
        except ValueError:
            messagebox.showerror("Invalid", "Quantity and Price must be numbers")
            return
        amount = qty * price
        self.current_items.append({
            "description": desc,
            "quantity": qty,
            "unit_price": price,
            "amount": amount
        })
        self.items_tree.insert("", "end", values=(desc, qty, f"{price:.2f}", f"{amount:.2f}"))
        self.item_desc.delete(0, tk.END)
        self.item_qty.delete(0, tk.END)
        self.item_qty.insert(0, "1")
        self.item_price.delete(0, tk.END)
        self.recalculate_totals()

    def remove_item(self):
        selected = self.items_tree.selection()
        if not selected:
            return
        idx = self.items_tree.index(selected[0])
        self.items_tree.delete(selected[0])
        del self.current_items[idx]
        self.recalculate_totals()

    def recalculate_totals(self):
        subtotal = sum(item["amount"] for item in self.current_items)
        try:
            discount = float(self.discount_var.get() or 0)
        except ValueError:
            discount = 0
        try:
            tax_rate = float(self.tax_rate_var.get() or 0)
        except ValueError:
            tax_rate = 0
        taxable = max(subtotal - discount, 0)
        tax_amount = taxable * (tax_rate / 100)
        total = taxable + tax_amount

        self.subtotal_var.set(f"₹ {subtotal:,.2f}")
        self.tax_var.set(f"₹ {tax_amount:,.2f}")
        self.total_var.set(f"₹ {total:,.2f}")

    def get_selected_customer_id(self):
        val = self.customer_var.get()
        if not val or "|" not in val:
            return None
        return int(val.split("|")[0].strip())

    def save_invoice_to_db(self):
        cust_id = self.get_selected_customer_id()
        if not cust_id:
            messagebox.showwarning("Required", "Please select a customer")
            return None
        if not self.current_items:
            messagebox.showwarning("Required", "Please add at least one item")
            return None

        try:
            inv_date = self.inv_date_var.get()
            due_date = self.due_date_var.get() or None
            subtotal = sum(i["amount"] for i in self.current_items)
            discount = float(self.discount_var.get() or 0)
            tax_rate = float(self.tax_rate_var.get() or 0)
            taxable = max(subtotal - discount, 0)
            tax_amount = taxable * (tax_rate / 100)
            total = taxable + tax_amount
            notes = self.notes_text.get("1.0", tk.END).strip()

            inv_id, inv_number = self.db.create_invoice(
                customer_id=cust_id,
                invoice_date=inv_date,
                due_date=due_date,
                subtotal=subtotal,
                tax_rate=tax_rate,
                tax_amount=tax_amount,
                discount=discount,
                total_amount=total,
                notes=notes,
                items=self.current_items
            )
            return inv_id, inv_number
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save invoice:\n{e}")
            return None

    def save_and_generate(self):
        result = self.save_invoice_to_db()
        if not result:
            return
        inv_id, inv_number = result
        inv = self.db.get_invoice_by_id(inv_id)
        try:
            path = generate_invoice_pdf(inv, self.agency)
            self.refresh_invoice_list()
            messagebox.showinfo("Success", f"Invoice {inv_number} saved & PDF generated!\n\n{path}")
            # Optionally open folder
            if messagebox.askyesno("Open", "Open the PDF folder?"):
                os.startfile(PDF_OUTPUT_DIR) if sys.platform == "win32" else os.system(f'xdg-open "{PDF_OUTPUT_DIR}"')
        except Exception as e:
            messagebox.showerror("PDF Error", str(e))

    def save_pdf_and_email(self):
        result = self.save_invoice_to_db()
        if not result:
            return
        inv_id, inv_number = result
        inv = self.db.get_invoice_by_id(inv_id)

        # Generate PDF
        try:
            path = generate_invoice_pdf(inv, self.agency)
        except Exception as e:
            messagebox.showerror("PDF Error", str(e))
            return

        # Ask for Gmail credentials
        email_popup = tk.Toplevel(self.root)
        email_popup.title("Send Invoice via Gmail")
        email_popup.geometry("400x280")
        email_popup.transient(self.root)
        email_popup.grab_set()

        tk.Label(email_popup, text="Send Invoice to Customer", font=("Segoe UI", 12, "bold")).pack(pady=10)
        tk.Label(email_popup, text=f"To: {inv.get('customer_email') or 'No email on file'}").pack()

        tk.Label(email_popup, text="Your Gmail Address:").pack(anchor="w", padx=20, pady=(15, 2))
        sender_e = tk.Entry(email_popup, width=40)
        sender_e.pack(padx=20)
        sender_e.insert(0, DEFAULT_SENDER_EMAIL or self.agency.get("email", ""))

        tk.Label(email_popup, text="Gmail App Password:").pack(anchor="w", padx=20, pady=(10, 2))
        pass_e = tk.Entry(email_popup, width=40, show="*")
        pass_e.pack(padx=20)
        pass_e.insert(0, DEFAULT_SENDER_APP_PASSWORD)

        tk.Label(email_popup, text="(Generate App Password from Google Account → Security)",
                 font=("Segoe UI", 8), fg="gray").pack(pady=5)

        def do_send():
            sender = sender_e.get().strip()
            app_pass = "".join(pass_e.get().split())
            recipient = inv.get("customer_email")
            if not recipient:
                messagebox.showerror("Error", "Customer has no email address.")
                return
            success, msg = send_invoice_email(
                sender_email=sender,
                sender_app_password=app_pass,
                recipient_email=recipient,
                invoice_number=inv_number,
                customer_name=inv.get("customer_name", "Customer"),
                pdf_path=path,
                agency_name=self.agency.get("agency_name", "ITVEDANT TRAVEL Agencies")
            )
            if success:
                messagebox.showinfo("Sent!", msg)
                email_popup.destroy()
                self.refresh_invoice_list()
                self.clear_invoice_form()
            else:
                messagebox.showerror("Email Failed", msg)

        tk.Button(email_popup, text="Send Email Now", command=do_send,
                  bg=self.accent, fg="white", font=("Segoe UI", 10, "bold"),
                  relief=tk.FLAT).pack(pady=15)

    def clear_invoice_form(self):
        self.current_items = []
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)
        self.item_desc.delete(0, tk.END)
        self.item_qty.delete(0, tk.END)
        self.item_qty.insert(0, "1")
        self.item_price.delete(0, tk.END)
        self.discount_var.set("0")
        self.tax_rate_var.set(str(DEFAULT_TAX_RATE))
        self.notes_text.delete("1.0", tk.END)
        self.notes_text.insert("1.0", "Payment due within 7 days.\nThank you for your business!")
        self.recalculate_totals()
        self.inv_date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.due_date_var.set((datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"))

    # ============================================================
    # CUSTOMERS TAB
    # ============================================================
    def build_customers_tab(self):
        frame = self.tab_customers

        # Toolbar
        tool = tk.Frame(frame, bg=self.bg)
        tool.pack(fill=tk.X, padx=5, pady=5)
        tk.Button(tool, text="➕ Add Customer", command=self.quick_add_customer,
                  bg=self.primary, fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        tk.Button(tool, text="✏ Edit", command=self.edit_customer,
                  bg="#ed8936", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        tk.Button(tool, text="🗑 Delete", command=self.delete_customer,
                  bg="#e53e3e", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        tk.Button(tool, text="🔄 Refresh", command=self.refresh_customer_list,
                  relief=tk.FLAT).pack(side=tk.LEFT, padx=2)

        tk.Label(tool, text="Search:", bg=self.bg).pack(side=tk.LEFT, padx=(20, 5))
        self.cust_search = tk.Entry(tool, width=25)
        self.cust_search.pack(side=tk.LEFT)
        self.cust_search.bind("<KeyRelease>", lambda e: self.search_customers())

        # Tree
        cols = ("id", "name", "email", "phone", "address")
        self.cust_tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)
        for c, t, w in [("id", "ID", 50), ("name", "Name", 180), ("email", "Email", 200),
                        ("phone", "Phone", 120), ("address", "Address", 300)]:
            self.cust_tree.heading(c, text=t)
            self.cust_tree.column(c, width=w)
        self.cust_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        scroll = ttk.Scrollbar(self.cust_tree, orient="vertical", command=self.cust_tree.yview)
        self.cust_tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def refresh_customer_list(self):
        for i in self.cust_tree.get_children():
            self.cust_tree.delete(i)
        for c in self.db.get_all_customers():
            self.cust_tree.insert("", "end", values=(
                c["id"], c["name"], c["email"] or "", c["phone"] or "", c["address"] or ""
            ))

    def search_customers(self):
        keyword = self.cust_search.get().strip()
        for i in self.cust_tree.get_children():
            self.cust_tree.delete(i)
        results = self.db.search_customers(keyword) if keyword else self.db.get_all_customers()
        for c in results:
            self.cust_tree.insert("", "end", values=(
                c["id"], c["name"], c["email"] or "", c["phone"] or "", c["address"] or ""
            ))

    def edit_customer(self):
        sel = self.cust_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a customer first")
            return
        vals = self.cust_tree.item(sel[0])["values"]
        cust_id = vals[0]

        popup = tk.Toplevel(self.root)
        popup.title("Edit Customer")
        popup.geometry("350x280")
        popup.transient(self.root)
        popup.grab_set()

        tk.Label(popup, text="Name *").pack(anchor="w", padx=15, pady=(15, 2))
        name_e = tk.Entry(popup, width=40)
        name_e.insert(0, vals[1])
        name_e.pack(padx=15)

        tk.Label(popup, text="Email").pack(anchor="w", padx=15, pady=(8, 2))
        email_e = tk.Entry(popup, width=40)
        email_e.insert(0, vals[2])
        email_e.pack(padx=15)

        tk.Label(popup, text="Phone").pack(anchor="w", padx=15, pady=(8, 2))
        phone_e = tk.Entry(popup, width=40)
        phone_e.insert(0, vals[3])
        phone_e.pack(padx=15)

        tk.Label(popup, text="Address").pack(anchor="w", padx=15, pady=(8, 2))
        addr_e = tk.Entry(popup, width=40)
        addr_e.insert(0, vals[4])
        addr_e.pack(padx=15)

        def save():
            name = name_e.get().strip()
            if not name:
                messagebox.showwarning("Required", "Name required")
                return
            self.db.update_customer(cust_id, name, email_e.get().strip(),
                                    phone_e.get().strip(), addr_e.get().strip())
            self.refresh_customer_list()
            self.load_customers_combo()
            popup.destroy()
            messagebox.showinfo("Updated", "Customer updated")

        tk.Button(popup, text="Update", command=save, bg=self.primary, fg="white",
                  relief=tk.FLAT).pack(pady=15)

    def delete_customer(self):
        sel = self.cust_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a customer")
            return
        vals = self.cust_tree.item(sel[0])["values"]
        if messagebox.askyesno("Confirm", f"Delete customer '{vals[1]}'?\n(This will also delete related invoices)"):
            self.db.delete_customer(vals[0])
            self.refresh_customer_list()
            self.load_customers_combo()
            messagebox.showinfo("Deleted", "Customer deleted")

    # ============================================================
    # INVOICES TAB
    # ============================================================
    def build_invoices_tab(self):
        frame = self.tab_invoices

        tool = tk.Frame(frame, bg=self.bg)
        tool.pack(fill=tk.X, padx=5, pady=5)
        tk.Button(tool, text="📄 Generate / View PDF", command=self.view_invoice_pdf,
                  bg=self.primary, fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        tk.Button(tool, text="📧 Email Invoice", command=self.email_existing_invoice,
                  bg=self.accent, fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        tk.Button(tool, text="✓ Mark as Paid", command=lambda: self.change_status("Paid"),
                  bg="#38a169", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        tk.Button(tool, text="🗑 Delete", command=self.delete_selected_invoice,
                  bg="#e53e3e", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
        tk.Button(tool, text="🔄 Refresh", command=self.refresh_invoice_list,
                  relief=tk.FLAT).pack(side=tk.LEFT, padx=2)

        cols = ("id", "number", "customer", "date", "total", "status")
        self.inv_tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)
        for c, t, w in [("id", "ID", 40), ("number", "Invoice #", 140), ("customer", "Customer", 180),
                        ("date", "Date", 100), ("total", "Total (₹)", 100), ("status", "Status", 80)]:
            self.inv_tree.heading(c, text=t)
            self.inv_tree.column(c, width=w, anchor="center" if c != "customer" else "w")
        self.inv_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def refresh_invoice_list(self):
        for i in self.inv_tree.get_children():
            self.inv_tree.delete(i)
        for inv in self.db.get_all_invoices():
            self.inv_tree.insert("", "end", values=(
                inv["id"], inv["invoice_number"], inv["customer_name"],
                str(inv["invoice_date"]), f"{float(inv['total_amount']):,.2f}", inv["status"]
            ))

    def get_selected_invoice_id(self):
        sel = self.inv_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an invoice")
            return None
        return self.inv_tree.item(sel[0])["values"][0]

    def view_invoice_pdf(self):
        inv_id = self.get_selected_invoice_id()
        if not inv_id:
            return
        inv = self.db.get_invoice_by_id(inv_id)
        try:
            path = generate_invoice_pdf(inv, self.agency)
            messagebox.showinfo("PDF Ready", f"PDF generated:\n{path}")
            if sys.platform == "win32":
                os.startfile(path)
            else:
                os.system(f'xdg-open "{path}"')
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def email_existing_invoice(self):
        inv_id = self.get_selected_invoice_id()
        if not inv_id:
            return
        inv = self.db.get_invoice_by_id(inv_id)
        if not inv.get("customer_email"):
            messagebox.showerror("No Email", "This customer has no email address.")
            return
        try:
            path = generate_invoice_pdf(inv, self.agency)
        except Exception as e:
            messagebox.showerror("PDF Error", str(e))
            return

        # Same email popup as before
        email_popup = tk.Toplevel(self.root)
        email_popup.title("Email Invoice")
        email_popup.geometry("400x260")
        email_popup.transient(self.root)
        email_popup.grab_set()

        tk.Label(email_popup, text=f"Send {inv['invoice_number']}", font=("Segoe UI", 11, "bold")).pack(pady=8)
        tk.Label(email_popup, text=f"To: {inv['customer_email']}").pack()

        tk.Label(email_popup, text="Your Gmail:").pack(anchor="w", padx=20, pady=(12, 2))
        sender_e = tk.Entry(email_popup, width=40)
        sender_e.pack(padx=20)
        sender_e.insert(0, DEFAULT_SENDER_EMAIL or self.agency.get("email", ""))

        tk.Label(email_popup, text="App Password:").pack(anchor="w", padx=20, pady=(8, 2))
        pass_e = tk.Entry(email_popup, width=40, show="*")
        pass_e.pack(padx=20)
        pass_e.insert(0, DEFAULT_SENDER_APP_PASSWORD)

        def do_send():
            success, msg = send_invoice_email(
                sender_e.get().strip(), "".join(pass_e.get().split()),
                inv["customer_email"], inv["invoice_number"],
                inv["customer_name"], path,
                self.agency.get("agency_name", "ITVEDANT TRAVEL Agencies")
            )
            if success:
                messagebox.showinfo("Sent", msg)
                email_popup.destroy()
            else:
                messagebox.showerror("Failed", msg)

        tk.Button(email_popup, text="Send Now", command=do_send,
                  bg=self.accent, fg="white", relief=tk.FLAT, font=("Segoe UI", 10, "bold")).pack(pady=15)

    def change_status(self, status):
        inv_id = self.get_selected_invoice_id()
        if not inv_id:
            return
        self.db.update_invoice_status(inv_id, status)
        self.refresh_invoice_list()
        messagebox.showinfo("Updated", f"Status changed to {status}")

    def delete_selected_invoice(self):
        inv_id = self.get_selected_invoice_id()
        if not inv_id:
            return
        if messagebox.askyesno("Confirm", "Delete this invoice permanently?"):
            self.db.delete_invoice(inv_id)
            self.refresh_invoice_list()

    # ============================================================
    # SETTINGS TAB
    # ============================================================
    def build_settings_tab(self):
        frame = self.tab_settings
        canvas = tk.Canvas(frame, bg="white")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg="white")

        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        tk.Label(scrollable, text="Agency / Company Details", font=("Segoe UI", 13, "bold"),
                 bg="white", fg=self.primary).grid(row=0, column=0, columnspan=2, pady=15, padx=20, sticky="w")

        fields = [
            ("agency_name", "Agency Name"),
            ("address", "Address"),
            ("phone", "Phone"),
            ("email", "Email"),
            ("gstin", "GSTIN"),
            ("website", "Website"),
            ("bank_name", "Bank Name"),
            ("account_no", "Account Number"),
            ("ifsc", "IFSC Code"),
        ]
        self.settings_vars = {}
        for i, (key, label) in enumerate(fields, 1):
            tk.Label(scrollable, text=label, bg="white", font=("Segoe UI", 9)).grid(row=i, column=0, sticky="w", padx=20, pady=4)
            var = tk.StringVar(value=self.agency.get(key, "") or "")
            self.settings_vars[key] = var
            tk.Entry(scrollable, textvariable=var, width=50).grid(row=i, column=1, sticky="w", padx=10, pady=4)

        def save_settings():
            data = {k: v.get().strip() for k, v in self.settings_vars.items()}
            self.db.update_agency_settings(data)
            self.agency = self.db.get_agency_settings()
            messagebox.showinfo("Saved", "Agency settings updated successfully!")

        tk.Button(scrollable, text="💾 Save Settings", command=save_settings,
                  bg=self.primary, fg="white", font=("Segoe UI", 10, "bold"),
                  relief=tk.FLAT).grid(row=len(fields)+1, column=0, columnspan=2, pady=20)

        # Help section
        help_text = """
How to send emails via Gmail:
1. Go to your Google Account → Security
2. Enable 2-Step Verification
3. Create an "App Password" for Mail
4. Use that 16-character password (not your normal Gmail password)
        """
        tk.Label(scrollable, text=help_text, bg="white", fg="#4a5568",
                 font=("Segoe UI", 8), justify=tk.LEFT).grid(row=len(fields)+2, column=0, columnspan=2, padx=20, sticky="w")


def main():
    root = tk.Tk()
    app = TravelInvoiceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
