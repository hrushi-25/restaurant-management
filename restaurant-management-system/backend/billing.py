"""
Billing module - GST, discounts, split bill, PDF generation.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
import database as db
from datetime import datetime
import io


def calculate_bill(subtotal: float, discount_type: str = None, discount_value: float = 0, gst_rate: float = None):
    """Calculate bill with GST and discount."""
    if gst_rate is None:
        gst_rate = db.SETTINGS["gst_rate"]

    discount_amount = 0
    if discount_type == "percentage":
        discount_amount = round(subtotal * discount_value / 100, 2)
    elif discount_type == "fixed":
        discount_amount = min(discount_value, subtotal)

    taxable = subtotal - discount_amount
    gst_amount = round(taxable * gst_rate / 100, 2)
    total = round(taxable + gst_amount, 2)

    return {
        "subtotal": subtotal,
        "discount_amount": discount_amount,
        "gst_rate": gst_rate,
        "gst_amount": gst_amount,
        "total": total
    }


def split_bill(total: float, split_count: int):
    """Split bill equally among given count."""
    per_person = round(total / split_count, 2)
    return {
        "total": total,
        "split_count": split_count,
        "per_person": per_person
    }


def generate_bill_pdf(order: dict) -> bytes:
    """Generate a clean PDF invoice for an order."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=(80 * mm, 250 * mm),
                           leftMargin=5 * mm, rightMargin=5 * mm,
                           topMargin=5 * mm, bottomMargin=5 * mm)

    styles = getSampleStyleSheet()
    center_style = ParagraphStyle('Center', parent=styles['Normal'], alignment=TA_CENTER, fontSize=8)
    title_style = ParagraphStyle('Title2', parent=styles['Normal'], alignment=TA_CENTER, fontSize=12, spaceAfter=2 * mm)
    right_style = ParagraphStyle('Right', parent=styles['Normal'], alignment=TA_RIGHT, fontSize=8)
    small_style = ParagraphStyle('Small', parent=styles['Normal'], alignment=TA_CENTER, fontSize=7)

    elements = []

    # Header
    elements.append(Paragraph(f"<b>{db.SETTINGS['restaurant_name']}</b>", title_style))
    elements.append(Paragraph(db.SETTINGS['restaurant_address'], small_style))
    elements.append(Paragraph(f"Ph: {db.SETTINGS['restaurant_phone']}", small_style))
    elements.append(Spacer(1, 3 * mm))
    elements.append(Paragraph("=" * 40, center_style))

    # Order info
    elements.append(Paragraph(f"Bill No: {order['id']}", center_style))
    elements.append(Paragraph(f"Table: {order['table_number']}", center_style))
    elements.append(Paragraph(f"Date: {order['created_at'][:16]}", center_style))
    elements.append(Paragraph(f"Waiter: {order['waiter_name']}", center_style))
    elements.append(Spacer(1, 2 * mm))
    elements.append(Paragraph("-" * 40, center_style))

    # Items table
    table_data = [["Item", "Qty", "Price", "Total"]]
    for item in order["items"]:
        table_data.append([
            item["menu_item_name"][:18],
            str(item["quantity"]),
            f"₹{item['price']}",
            f"₹{item['total']}"
        ])

    t = Table(table_data, colWidths=[30 * mm, 10 * mm, 15 * mm, 15 * mm])
    t.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('LINEBELOW', (0, 0), (-1, 0), 0.5, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 2 * mm))
    elements.append(Paragraph("-" * 40, center_style))

    # Totals
    elements.append(Paragraph(f"Subtotal: ₹{order['subtotal']}", right_style))
    if order['discount_amount'] > 0:
        elements.append(Paragraph(f"Discount: -₹{order['discount_amount']}", right_style))
    elements.append(Paragraph(f"GST ({db.SETTINGS['gst_rate']}%): ₹{order['gst_amount']}", right_style))
    elements.append(Spacer(1, 1 * mm))
    elements.append(Paragraph("=" * 40, center_style))

    total_style = ParagraphStyle('Total', parent=styles['Normal'], alignment=TA_RIGHT, fontSize=11, fontName='Helvetica-Bold')
    elements.append(Paragraph(f"TOTAL: ₹{order['total']}", total_style))
    elements.append(Paragraph("=" * 40, center_style))

    # Payment method
    if order.get('payment_method'):
        elements.append(Spacer(1, 2 * mm))
        elements.append(Paragraph(f"Payment: {order['payment_method'].upper()}", center_style))

    # Footer
    elements.append(Spacer(1, 3 * mm))
    elements.append(Paragraph("Thank you for dining with us!", small_style))
    elements.append(Paragraph("Visit again!", small_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
