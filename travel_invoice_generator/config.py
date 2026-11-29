# config.py
# Database and default configuration for Travel Invoice Generator

# ========== MySQL Database Credentials ==========
# Change these according to your MySQL setup
DB_HOST = "127.0.0.1"
DB_USER = "root"
DB_PASSWORD = "root"   # <-- CHANGE THIS
DB_NAME = "travel_invoice_db"

# ========== Default Tax Rate (GST %) ==========
DEFAULT_TAX_RATE = 18.0

# ========== Email (Gmail) Settings ==========
# You need a Gmail App Password (not your normal password)
# Generate at: https://myaccount.google.com/apppasswords
# These defaults are prefilled in the email dialogs and can be overridden.
DEFAULT_SENDER_EMAIL = "amitpasa7715@gmail.com"
DEFAULT_SENDER_APP_PASSWORD = "skcd ibnm nthv coqv"

# ========== PDF Output Folder ==========
PDF_OUTPUT_DIR = "invoices_pdf"
