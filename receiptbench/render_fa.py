"""Build a Persian image from the fields of a synthetic DocFlow record."""
from io import BytesIO

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

from .assets import ROOT, file_hash

FONT = ROOT / "fonts/Vazirmatn-Regular.ttf"
FONT_SHA = "b69fd4c680b8f3f225feabcc655a2c585d97627b8f5f5c0f9985e894069f3a56"
DIGITS = str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹٬")


def render_invoice(doc):
    if file_hash(FONT) != FONT_SHA:
        raise ValueError("Unexpected rendering font")
    image = Image.new("RGB", (880, 910), "white")
    draw = ImageDraw.Draw(image)
    body = ImageFont.truetype(str(FONT), 32, layout_engine=ImageFont.Layout.BASIC)
    heading = ImageFont.truetype(str(FONT), 42, layout_engine=ImageFont.Layout.BASIC)

    def line(y, text, font=body):
        logical = text.translate(DIGITS)
        visual = get_display(arabic_reshaper.reshape(logical), base_dir="R")
        draw.text((806, y), visual, font=font, fill="#131313", anchor="ra")

    line(54, "فاکتور خرید", heading)
    draw.line((70, 136, 810, 136), fill="#667480", width=2)
    line(160, f"فروشنده: {doc['vendor_name']}")
    line(228, f"شناسه مالیاتی: {doc['vendor_tax_id']}")
    line(296, f"شماره فاکتور: {doc['invoice_number']}")
    line(364, f"تاریخ: {doc['invoice_date_jalali']}")
    line(432, f"خریدار: {doc['buyer_name']}")
    draw.line((70, 530, 810, 530), fill="#b9c1c7", width=2)
    line(555, f"مبلغ پیش از مالیات: {doc['subtotal']:,} ریال")
    line(631, f"مالیات: {doc['tax_amount']:,} ریال")
    draw.line((70, 716, 810, 716), fill="#667480", width=2)
    line(745, f"مبلغ قابل پرداخت: {doc['total_amount']:,} ریال")
    output = BytesIO()
    image.save(output, format="PNG", optimize=False, compress_level=6)
    return output.getvalue()
