"""Course completion certificate generation (PNG and PDF) for SpeakPro AI."""

from __future__ import annotations

import io
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas


def generate_certificate_png(student_name: str, level: str, certificate_code: str, issued_at: str) -> bytes:
    """Render a crisp high-resolution PNG certificate using Pillow."""
    width, height = 1400, 990
    img = Image.new("RGB", (width, height), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    # Borders in SpeakPro Blue/Purple palette
    draw.rectangle([24, 24, width - 24, height - 24], outline="#5B4BDF", width=10)
    draw.rectangle([48, 48, width - 48, height - 48], outline="#2563EB", width=3)

    # Top header banner
    draw.rectangle([48, 48, width - 48, 200], fill="#EFF4FF")

    def _font(size: int, bold: bool = False):
        candidates = (
            ["arialbd.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/calibrib.ttf"]
            if bold
            else ["arial.ttf", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/calibri.ttf"]
        )
        for c in candidates:
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                continue
        return ImageFont.load_default()

    f_brand = _font(38, bold=True)
    f_title = _font(56, bold=True)
    f_sub = _font(28)
    f_name = _font(54, bold=True)
    f_body = _font(26)
    f_small = _font(20)

    def _center_text(y: int, text: str, font, fill: str) -> None:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((width - tw) // 2, y), text, font=font, fill=fill)

    _center_text(95, "SPEAKPRO AI – ENGLISH COMMUNICATION ACADEMY", f_brand, "#1E1B4B")
    _center_text(255, "CERTIFICATE OF ACHIEVEMENT", f_title, "#5B4BDF")
    _center_text(350, "This is proudly presented to", f_sub, "#475569")
    _center_text(425, student_name, f_name, "#1E1B4B")
    draw.line([300, 505, width - 300, 505], fill="#5B4BDF", width=3)

    _center_text(
        545,
        f"for successfully completing the {level} English Communication Program",
        f_body,
        "#334155",
    )
    _center_text(
        595,
        "including structured lessons, practice exercises, and level assessment.",
        f_body,
        "#334155",
    )

    _center_text(695, "Learn English | Listen | Speak | Practice | Test | Achieve", f_small, "#2563EB")

    draw.text((120, 815), f"Certificate ID: {certificate_code}", font=f_small, fill="#475569")
    draw.text((120, 850), f"Issued On: {issued_at[:10]}", font=f_small, fill="#475569")
    draw.text((width - 440, 830), "Verified by SpeakPro AI Academy", font=f_small, fill="#1E1B4B")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def generate_certificate_pdf(student_name: str, level: str, certificate_code: str, issued_at: str) -> bytes:
    """Render a vector PDF certificate using ReportLab."""
    buf = io.BytesIO()
    page_w, page_h = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(page_w, page_h))

    # Outer & inner borders
    c.setStrokeColor(colors.HexColor("#5B4BDF"))
    c.setLineWidth(6)
    c.rect(24, 24, page_w - 48, page_h - 48)
    c.setStrokeColor(colors.HexColor("#2563EB"))
    c.setLineWidth(2)
    c.rect(38, 38, page_w - 76, page_h - 76)

    # Header band
    c.setFillColor(colors.HexColor("#EFF4FF"))
    c.rect(39, page_h - 135, page_w - 78, 96, fill=1, stroke=0)

    c.setFillColor(colors.HexColor("#1E1B4B"))
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(page_w / 2, page_h - 92, "SPEAKPRO AI – ENGLISH COMMUNICATION ACADEMY")

    c.setFillColor(colors.HexColor("#5B4BDF"))
    c.setFont("Helvetica-Bold", 32)
    c.drawCentredString(page_w / 2, page_h - 190, "CERTIFICATE OF ACHIEVEMENT")

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica", 16)
    c.drawCentredString(page_w / 2, page_h - 235, "This certificate is proudly awarded to")

    c.setFillColor(colors.HexColor("#1E1B4B"))
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(page_w / 2, page_h - 285, student_name)

    c.setStrokeColor(colors.HexColor("#5B4BDF"))
    c.setLineWidth(1.5)
    c.line(page_w * 0.25, page_h - 300, page_w * 0.75, page_h - 300)

    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica", 15)
    c.drawCentredString(
        page_w / 2,
        page_h - 340,
        f"for successfully completing the {level} English Communication Curriculum",
    )
    c.drawCentredString(
        page_w / 2,
        page_h - 365,
        "and passing the required examination with verified performance.",
    )

    c.setFillColor(colors.HexColor("#2563EB"))
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(page_w / 2, page_h - 415, "Learn English | Listen | Speak | Practice | Test | Achieve")

    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica", 11)
    c.drawString(70, 75, f"Certificate ID: {certificate_code}")
    c.drawString(70, 56, f"Issued Date: {issued_at[:10]}")
    c.drawRightString(page_w - 70, 66, "SpeakPro AI Academy Verification")

    c.showPage()
    c.save()
    return buf.getvalue()
