from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime
import os

def generate_pdf(data):

    filename = f"quote_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join("quotations", filename)

    doc = SimpleDocTemplate(filepath)
    styles = getSampleStyleSheet()

    content = []

    customer = data.get("Customer", {})

    content.append(Paragraph("SOLAR QUOTATION REPORT", styles["Title"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph(f"Name: {customer.get('name','N/A')}", styles["BodyText"]))
    content.append(Paragraph(f"Phone: {customer.get('phone','N/A')}", styles["BodyText"]))
    content.append(Spacer(1, 10))

    content.append(Paragraph(f"Load: {data['Load']} W", styles["BodyText"]))
    content.append(Paragraph(f"Energy: {data['Energy']} Wh", styles["BodyText"]))

    content.append(Spacer(1, 10))

    panel = data["Panel"]
    battery = data["Battery"]
    inverter = data["Inverter"]
    pricing = data["Pricing"]

    content.append(Paragraph(f"Panel: {panel['panel_watt']}W × {panel['num_panels']}", styles["BodyText"]))
    content.append(Paragraph(f"Battery: {battery['battery_voltage']}V {battery['battery_capacity_ah']}Ah", styles["BodyText"]))
    content.append(Paragraph(f"Inverter: {inverter['inverter_size_kw']}kW", styles["BodyText"]))

    content.append(Spacer(1, 10))

    content.append(Paragraph(f"TOTAL: ₦{pricing['grand_total']}", styles["Title"]))

    doc.build(content)

    return filename