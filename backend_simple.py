from flask import Flask, request, send_file, send_from_directory
from flask_cors import CORS
from datetime import datetime
from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


app = Flask(__name__)
CORS(app)

# Try custom font, fallback to Helvetica if missing
FONT_NAME = "Helvetica"
try:
    pdfmetrics.registerFont(TTFont("Poppins", "fonts/Poppins-Regular.ttf"))
    FONT_NAME = "Poppins"
except Exception:
    FONT_NAME = "Helvetica"


@app.route("/")
def index():
    return send_from_directory(".", "index_simple.html")


@app.route("/script_simple.js")
def script():
    return send_from_directory(".", "script_simple.js")


@app.route("/api/generate-pdf", methods=["POST"])
def generate_pdf():
    data = request.json or {}

    hours = float(data.get("hours", 0) or 0)
    hourly_rate = float(data.get("hourlyRate", 0) or 0)
    vat = float(data.get("vat", 0) or 0)

    freelancer_name = data.get("freelancerName", "")
    freelancer_email = data.get("email", "")
    freelancer_phone = data.get("phone", "")

    client_name = data.get("clientName", "")
    client_email = data.get("clientEmail", "")
    client_phone = data.get("clientPhone", "")

    project_name = data.get("projectName", "")
    ai_description = data.get("aiDescription", "")

    subtotal = hours * hourly_rate
    vat_amount = subtotal * (vat / 100)
    total = subtotal + vat_amount

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    c.setFont(FONT_NAME, 20)
    c.drawString(50, height - 50, "RĒĶINS")

    c.setFont(FONT_NAME, 10)
    y = height - 100

    # Left column: provider
    c.drawString(50, y, f"Sniedzējs: {freelancer_name}")
    c.drawString(50, y - 15, f"E-pasts: {freelancer_email}")
    c.drawString(50, y - 30, f"Tālrunis: {freelancer_phone}")

    # Right column: client
    c.drawString(320, y, f"Klients: {client_name}")
    c.drawString(320, y - 15, f"E-pasts: {client_email}")
    c.drawString(320, y - 30, f"Tālrunis: {client_phone}")
    c.drawString(320, y - 60, f"Datums: {datetime.now().strftime('%d.%m.%Y')}")

    y -= 100

    c.drawString(50, y, f"Pakalpojums: {project_name}")
    y -= 20
    c.drawString(50, y, f"Stundas: {hours} x {hourly_rate:.2f} €")
    y -= 20
    c.drawString(50, y, f"Summa: {subtotal:.2f} €")
    c.drawString(50, y - 15, f"PVN ({vat:.0f}%): {vat_amount:.2f} €")

    c.setFont(FONT_NAME, 12)
    c.drawString(50, y - 40, f"KOPĀ: {total:.2f} €")

    if ai_description:
        y -= 90
        c.setFont(FONT_NAME, 10)
        c.drawString(50, y, "Projekta apraksts:")
        y -= 15
        for line in ai_description.split("\n"):
            c.drawString(50, y, line)
            y -= 14

    # Signatures
    y = 100
    c.line(50, y, 250, y)
    c.line(320, y, 520, y)
    c.drawString(50, y - 15, "Pakalpojuma sniedzēja paraksts")
    c.drawString(320, y - 15, "Klienta paraksts")

    c.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="rekins.pdf",
        mimetype="application/pdf",
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
