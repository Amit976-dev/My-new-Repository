# Travel Invoice Generator

A complete desktop application for **Travel Agents** built with:

- **Python + Tkinter** (GUI)
- **MySQL** (Database)
- **ReportLab** (Professional PDF invoices)
- **Gmail SMTP** (Send invoice directly to customer)

---

## Features

✅ Create professional invoices with multiple travel services (flights, hotels, packages, transfers…)  
✅ Customer management (Add / Edit / Delete / Search)  
✅ Auto-generated Invoice Numbers (`INV-20260729-001`)  
✅ GST calculation (configurable %)  
✅ Discount support  
✅ Beautiful PDF invoices with agency branding, bank details & GSTIN  
✅ **One-click Email** – PDF attached and sent to customer’s Gmail  
✅ View / re-generate / re-email past invoices  
✅ Mark invoices as Paid  
✅ Agency settings (name, address, GSTIN, bank details etc.)

---

## Setup Instructions (Windows / Mac / Linux)

### 1. Install MySQL
- Download & install MySQL Server if you don’t have it.
- Remember the `root` password.

### 2. Create the Database
Open MySQL Command Line or MySQL Workbench and run:

```sql
SOURCE setup_database.sql;
```

Or copy-paste the contents of `setup_database.sql`.

### 3. Install Python packages

```bash
pip install -r requirements.txt
```

### 4. Configure Database Credentials

Open `config.py` and update:

```python
DB_PASSWORD = "your_actual_mysql_root_password"
```

To change the agency name in an existing database, open the app's **Agency Settings** tab,
update **Agency Name**, and save. New databases use **ITVEDANT TRAVEL Agencies** by default.

### 5. Run the Application

```bash
python app.py
```

---

## How to Send Invoice via Gmail

1. Go to [Google Account → Security](https://myaccount.google.com/security)
2. Enable **2-Step Verification**
3. Under “App passwords” → Generate a new app password for **Mail**
4. Copy the 16-character password
5. Set `DEFAULT_SENDER_EMAIL` and `DEFAULT_SENDER_APP_PASSWORD` in `config.py`.
   The email dialogs will prefill these values; you can edit them before sending.
   The password must be a Gmail App Password, not your normal password.

The invoice PDF will be attached and emailed instantly.

---

## Folder Structure

```
travel_invoice_generator/
├── app.py                 # Main GUI application
├── db.py                  # MySQL operations
├── pdf_invoice.py         # PDF generation (ReportLab)
├── email_utils.py         # Gmail sending
├── config.py              # Settings (DB credentials etc.)
├── setup_database.sql     # Database schema + sample data
├── requirements.txt
├── README.md
└── invoices_pdf/          # Generated PDFs are saved here
```

---

## Sample Usage Flow

1. Go to **Agency Settings** → fill your travel agency name, GSTIN, bank details → Save
2. Go to **Customers** → Add your clients (or use the sample ones)
3. Go to **Create Invoice**:
   - Select customer
   - Add items (e.g. “Return Flight Mumbai-Goa 10-15 Aug”, Qty 2, Price 8500)
   - Adjust GST % or Discount if needed
   - Click **Save, PDF & Email to Customer**
4. Check **All Invoices** tab to view history, re-download PDF or re-send email

---

## Notes for Indian Travel Agents

- Default GST is set to **18%** (you can change per invoice)
- Invoice includes GSTIN and bank details for UPI / NEFT payments
- PDF is A4, clean, professional look suitable for clients

---

**Created for practical use by travel agents.**  
Feel free to customize agency name, colors, or add logo support later.
