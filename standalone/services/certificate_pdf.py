from __future__ import annotations

from io import BytesIO
from pathlib import Path

from django.utils import timezone
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


CERTIFICATE_FONT = "NinePointEightOneCertificateRegular"
CERTIFICATE_FONT_BOLD = "NinePointEightOneCertificateBold"
CERTIFICATE_FONT_ITALIC = "NinePointEightOneCertificateItalic"
_ASSET_ROOT = Path(__file__).resolve().parent.parent / "static" / "standalone" / "img"
_BACKGROUND_IMAGE_PATH = _ASSET_ROOT / "ninepointeightonebackground.png"
_FONT_PATHS = {
    CERTIFICATE_FONT: "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    CERTIFICATE_FONT_BOLD: "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    CERTIFICATE_FONT_ITALIC: "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Oblique.ttf",
}


def _register_certificate_fonts() -> None:
    for font_name, font_path in _FONT_PATHS.items():
        if font_name in pdfmetrics.getRegisteredFontNames():
            continue
        pdfmetrics.registerFont(TTFont(font_name, font_path))


def _draw_centered_text(pdf: canvas.Canvas, text: str, *, font_name: str, font_size: float, x: float, y: float, color: str) -> None:
    pdf.setFont(font_name, font_size)
    pdf.setFillColor(HexColor(color))
    pdf.drawCentredString(x, y, str(text or ""))


def _set_fill_alpha(pdf: canvas.Canvas, alpha: float) -> None:
    try:
        pdf.setFillAlpha(alpha)
    except AttributeError:
        return


def _draw_cover_image(
    pdf: canvas.Canvas,
    image: ImageReader,
    *,
    x: float,
    y: float,
    width: float,
    height: float,
) -> None:
    image_width, image_height = image.getSize()
    if image_width <= 0 or image_height <= 0:
        pdf.drawImage(image, x, y, width=width, height=height, mask="auto")
        return
    scale = max(width / image_width, height / image_height)
    draw_width = image_width * scale
    draw_height = image_height * scale
    draw_x = x + ((width - draw_width) / 2)
    draw_y = y + ((height - draw_height) / 2)
    pdf.drawImage(image, draw_x, draw_y, width=draw_width, height=draw_height, mask="auto")


def build_course_certificate_pdf(
    *,
    learner_name: str,
    course_title: str,
    issued_at=None,
) -> bytes:
    _register_certificate_fonts()
    issue_date = timezone.localdate(issued_at or timezone.now())
    page_width, page_height = landscape(A4)
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=(page_width, page_height))

    if _BACKGROUND_IMAGE_PATH.exists():
        _draw_cover_image(
            pdf,
            ImageReader(str(_BACKGROUND_IMAGE_PATH)),
            x=0,
            y=0,
            width=page_width,
            height=page_height,
        )
    else:
        pdf.setFillColor(HexColor("#d9f3ea"))
        pdf.rect(0, 0, page_width, page_height, stroke=0, fill=1)

    panel_width = page_width - (44 * mm)
    panel_height = page_height - (40 * mm)
    panel_x = (page_width - panel_width) / 2
    panel_y = (page_height - panel_height) / 2

    pdf.saveState()
    _set_fill_alpha(pdf, 0.9)
    pdf.setFillColor(HexColor("#ffffff"))
    pdf.roundRect(panel_x, panel_y, panel_width, panel_height, 9 * mm, stroke=0, fill=1)
    pdf.restoreState()

    pdf.saveState()
    pdf.setStrokeColor(HexColor("#72d2c1"))
    pdf.setLineWidth(1.4)
    pdf.roundRect(panel_x, panel_y, panel_width, panel_height, 9 * mm, stroke=1, fill=0)
    pdf.restoreState()

    center_x = page_width / 2
    top_y = panel_y + panel_height - (24 * mm)

    _draw_centered_text(
        pdf,
        "NINE POINT EIGHT ONE Certificate of Completion",
        font_name=CERTIFICATE_FONT_BOLD,
        font_size=22,
        x=center_x,
        y=top_y,
        color="#11765e",
    )
    _draw_centered_text(
        pdf,
        str(course_title or "NINE POINT EIGHT ONE course"),
        font_name=CERTIFICATE_FONT,
        font_size=15,
        x=center_x,
        y=top_y - (10 * mm),
        color="#275b51",
    )
    _draw_centered_text(
        pdf,
        str(learner_name or "Jane Bloggs"),
        font_name=CERTIFICATE_FONT_BOLD,
        font_size=27,
        x=center_x,
        y=top_y - (30 * mm),
        color="#173559",
    )

    statement = (
        f"has successfully completed {course_title or 'this NINE POINT EIGHT ONE course'} and reached full coverage "
        "across every counted course block."
    )
    wrapped_statement = simpleSplit(statement, CERTIFICATE_FONT, 14, panel_width - (38 * mm))
    text_y = top_y - (46 * mm)
    for line in wrapped_statement:
        _draw_centered_text(
            pdf,
            line,
            font_name=CERTIFICATE_FONT,
            font_size=14,
            x=center_x,
            y=text_y,
            color="#36557f",
        )
        text_y -= 7 * mm

    _draw_centered_text(
        pdf,
        f"Issued on {issue_date.day} {issue_date.strftime('%B %Y')}",
        font_name=CERTIFICATE_FONT,
        font_size=12,
        x=center_x,
        y=panel_y + (24 * mm),
        color="#4d6d68",
    )

    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
