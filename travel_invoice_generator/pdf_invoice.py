# pdf_invoice.py
# Professional PDF Invoice Generator using ReportLab

import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from config import PDF_OUTPUT_DIR


def ensure_pdf_dir():
    """Create the invoices_pdf folder if it doesn't exist"""
    try:
        if not os.path.exists(PDF_OUTPUT_DIR):
            os.makedirs(PDF_OUTPUT_DIR)
            print(f"Created PDF folder: {PDF_OUTPUT_DIR}")
    except Exception as e:
        raise Exception(f"Cannot create PDF folder '{PDF_OUTPUT_DIR}': {e}")


def generate_invoice_pdf(invoice_data: dict, agency: dict, output_path: str = None) -> str:
    """
    Generate a professional travel invoice PDF.
    
    invoice_data must contain:
        invoice_number, invoice_date, due_date, customer_name, customer_email,
        customer_phone, customer_address, items (list of dicts),
        subtotal, tax_rate, tax_amount, discount, total_amount, notes, status
    """
    if not invoice_data:
        raise Exception("Invoice data is empty / None")

    if "invoice_number" not in invoice_data:
        raise Exception("Invoice number missing in data")

    ensure_pdf_dir()

    if output_path is None:
        safe_name = str(invoice_data["invoice_number"]).replace("/", "-")
        output_path = os.path.join(PDF_OUTPUT_DIR, f"{safe_name}.pdf")

    print(f"Generating PDF at: {output_path}")

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm
    )

    styles = getSampleStyleSheet()

    # Custom styles
    styles.add(ParagraphStyle(
        name="AgencyName",
        fontSize=18,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1a365d"),
        spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name="AgencyInfo",
        fontSize=8,
        fontName="Helvetica",
        textColor=colors.HexColor("#4a5568"),
        leading=11
    ))
    styles.add(ParagraphStyle(
        name="InvoiceTitle",
        fontSize=22,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#2b6cb0"),
        alignment=TA_RIGHT
    ))
    styles.add(ParagraphStyle(
        name="SectionHeader",
        fontSize=10,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#2d3748"),
        spaceBefore=8,
        spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="NormalSmall",
        fontSize=9,
        fontName="Helvetica",
        leading=12
    ))
    styles.add(ParagraphStyle(
        name="RightAlign",
        fontSize=9,
        fontName="Helvetica",
        alignment=TA_RIGHT
    ))
    styles.add(ParagraphStyle(
        name="TotalLabel",
        fontSize=11,
        fontName="Helvetica-Bold",
        alignment=TA_RIGHT
    ))
    styles.add(ParagraphStyle(
        name="TotalValue",
        fontSize=12,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1a365d"),
        alignment=TA_RIGHT
    ))
    styles.add(ParagraphStyle(
        name="Footer",
        fontSize=8,
        fontName="Helvetica",
        textColor=colors.HexColor("#718096"),
        alignment=TA_CENTER
    ))
    styles.add(ParagraphStyle(
        name="Notes",
        fontSize=8,
        fontName="Helvetica-Oblique",
        textColor=colors.HexColor("#4a5568"),
        leading=11
    ))

    story = []

    # ========== HEADER ==========
    agency_name = agency.get("agency_name") or "ITVEDANT TRAVEL Agencies"
    agency_address = (agency.get("address") or "").replace("\n", "<br/>")
    agency_contact = f"Phone: {agency.get('phone') or ''} | Email: {agency.get('email') or ''}"
    if agency.get("gstin"):
        agency_contact += f"<br/>GSTIN: {agency.get('gstin')}"
    if agency.get("website"):
        agency_contact += f"<br/>{agency.get('website')}"

    header_data = [
        [
            Paragraph(f"<b>{agency_name}</b>", styles["AgencyName"]),
            Paragraph("INVOICE", styles["InvoiceTitle"])
        ],
        [
            Paragraph(agency_address + "<br/>" + agency_contact, styles["AgencyInfo"]),
            Paragraph(
                f"<b>Invoice #:</b> {invoice_data['invoice_number']}<br/>"
                f"<b>Date:</b> {str(invoice_data.get('invoice_date', ''))}<br/>"
                f"<b>Due Date:</b> {str(invoice_data.get('due_date') or '-')}<br/>"
                f"<b>Status:</b> {invoice_data.get('status', 'Unpaid')}",
                styles["RightAlign"]
            )
        ]
    ]

    header_table = Table(header_data, colWidths=[110 * mm, 70 * mm])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (1, 1), (1, 1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2b6cb0"), spaceBefore=2, spaceAfter=8))

    # ========== BILL TO ==========
    story.append(Paragraph("BILL TO", styles["SectionHeader"]))
    customer_info = (
        f"<b>{invoice_data.get('customer_name', '')}</b><br/>"
        f"{invoice_data.get('customer_address', '') or ''}<br/>"
        f"Phone: {invoice_data.get('customer_phone', '') or '-'} | "
        f"Email: {invoice_data.get('customer_email', '') or '-'}"
    )
    story.append(Paragraph(customer_info, styles["NormalSmall"]))
    story.append(Spacer(1, 8))

    # ========== ITEMS TABLE ==========
    story.append(Paragraph("TRAVEL SERVICES / ITEMS", styles["SectionHeader"]))

    # Table header
    table_data = [
        [
            Paragraph("<b>#</b>", styles["NormalSmall"]),
            Paragraph("<b>Description</b>", styles["NormalSmall"]),
            Paragraph("<b>Qty</b>", styles["NormalSmall"]),
            Paragraph("<b>Unit Price (₹)</b>", styles["NormalSmall"]),
            Paragraph("<b>Amount (₹)</b>", styles["NormalSmall"]),
        ]
    ]

    for idx, item in enumerate(invoice_data.get("items", []), 1):
        table_data.append([
            Paragraph(str(idx), styles["NormalSmall"]),
            Paragraph(item.get("description", ""), styles["NormalSmall"]),
            Paragraph(str(item.get("quantity", 1)), styles["NormalSmall"]),
            Paragraph(f"{float(item.get('unit_price', 0)):.2f}", styles["NormalSmall"]),
            Paragraph(f"{float(item.get('amount', 0)):.2f}", styles["NormalSmall"]),
        ])

    items_table = Table(table_data, colWidths=[10 * mm, 90 * mm, 18 * mm, 30 * mm, 30 * mm])
    items_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2b6cb0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e0")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f7fafc")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f7fafc"), colors.white]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 10))

    # ========== TOTALS ==========
    subtotal = float(invoice_data.get("subtotal", 0))
    tax_rate = float(invoice_data.get("tax_rate", 18))
    tax_amount = float(invoice_data.get("tax_amount", 0))
    discount = float(invoice_data.get("discount", 0))
    total = float(invoice_data.get("total_amount", 0))

    totals_data = [
        [Paragraph("Subtotal:", styles["RightAlign"]),
         Paragraph(f"₹ {subtotal:,.2f}", styles["RightAlign"])],
    ]
    if discount > 0:
        totals_data.append([
            Paragraph("Discount:", styles["RightAlign"]),
            Paragraph(f"- ₹ {discount:,.2f}", styles["RightAlign"])
        ])
    totals_data.append([
        Paragraph(f"GST ({tax_rate}%):", styles["RightAlign"]),
        Paragraph(f"₹ {tax_amount:,.2f}", styles["RightAlign"])
    ])
    totals_data.append([
        Paragraph("<b>TOTAL AMOUNT:</b>", styles["TotalLabel"]),
        Paragraph(f"<b>₹ {total:,.2f}</b>", styles["TotalValue"])
    ])

    totals_table = Table(totals_data, colWidths=[130 * mm, 40 * mm])
    totals_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEABOVE", (0, -1), (-1, -1), 1.5, colors.HexColor("#2b6cb0")),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#ebf8ff")),
    ]))
    story.append(totals_table)
    story.append(Spacer(1, 12))

    # ========== BANK DETAILS & NOTES ==========
    bank_info = (
        f"<b>Bank Details for Payment:</b><br/>"
        f"Bank: {agency.get('bank_name') or ''}<br/>"
        f"A/C No: {agency.get('account_no') or ''}<br/>"
        f"IFSC: {agency.get('ifsc') or ''}"
    )
    story.append(Paragraph(bank_info, styles["NormalSmall"]))
    story.append(Spacer(1, 6))

    notes = invoice_data.get("notes") or ""
    if notes.strip():
        story.append(Paragraph("<b>Notes / Terms:</b>", styles["SectionHeader"]))
        story.append(Paragraph(notes.replace("\n", "<br/>"), styles["Notes"]))

    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#a0aec0"), spaceBefore=5, spaceAfter=5))
    story.append(Paragraph(
        "Thank you for choosing us for your travel needs! Have a wonderful journey.",
        styles["Footer"]
    ))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%d %b %Y %H:%M')} | This is a computer generated invoice.",
        styles["Footer"]
    ))

    # Build PDF
    doc.build(story)
    return output_path
