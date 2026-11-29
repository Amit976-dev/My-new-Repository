# email_utils.py
# Send invoice PDF via Gmail SMTP

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders


def send_invoice_email(
    sender_email: str,
    sender_app_password: str,
    recipient_email: str,
    invoice_number: str,
    customer_name: str,
    pdf_path: str,
    agency_name: str = "ITVEDANT TRAVEL Agencies"
) -> tuple[bool, str]:
    """
    Send the invoice PDF as attachment via Gmail.
    Returns (success: bool, message: str)
    """
    if not sender_email or not sender_app_password:
        return False, "Sender email or App Password is missing."

    if not recipient_email:
        return False, "Customer email is missing. Cannot send."

    if not os.path.exists(pdf_path):
        return False, f"PDF file not found: {pdf_path}"

    try:
        # Create message
        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = recipient_email
        msg["Subject"] = f"Invoice {invoice_number} from {agency_name}"

        body = f"""Dear {customer_name},

Please find attached your invoice {invoice_number} from {agency_name}.

If you have any questions regarding this invoice, feel free to reply to this email.

Thank you for choosing us for your travel arrangements!

Best regards,
{agency_name}
"""
        msg.attach(MIMEText(body, "plain"))

        # Attach PDF
        with open(pdf_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        filename = os.path.basename(pdf_path)
        part.add_header("Content-Disposition", f"attachment; filename={filename}")
        msg.attach(part)

        # Connect to Gmail SMTP
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_app_password)
        server.send_message(msg)
        server.quit()

        return True, f"Invoice successfully sent to {recipient_email}"

    except smtplib.SMTPAuthenticationError:
        return False, "Authentication failed. Check your Gmail and App Password.\n(Use App Password, not normal password)"
    except Exception as e:
        return False, f"Failed to send email: {str(e)}"
