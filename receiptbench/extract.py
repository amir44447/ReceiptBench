"""Total extraction from OCR text. This module has no access to reference labels."""
import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal

DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬،كي", "01234567890123456789.,,کی")
NUMBER = r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?"
AMOUNT = re.compile(r"(?<![\d.,/\-])" + NUMBER + r"(?![\d,/]|\.\d|\s*%)")
SKIP = re.compile(r"\b(?:sub\s*[- ]?\s*total|total\s+(?:tax|gst|items?|qty|quantity|discount|savings?)|total\s+excl\w*|cash\s+tendered|change\s+due)\b"
                  r"|جمع\s*(?:جز[ءئ]|اقلام|تخفیف)|قبل از (?:تخفیف|مالیات)", re.I)
STRONG = re.compile(r"\b(?:grand\s+total|total\s+(?:payable|due|amount)|amount\s+(?:payable|due)|balance\s+due|net\s+total)\b"
                    r"|(?:مبلغ\s*)?قابل\s*پرداخت|جمع\s*کل|مبلغ\s*کل|(?:جمع|مبلغ)\s*نهایی", re.I)
PLAIN = re.compile(r"\b(?:total|jumlah)\b|جمع|مجموع", re.I)


def clean(text):
    text = unicodedata.normalize("NFKC", text).translate(DIGITS)
    return " ".join("".join(c for c in text if unicodedata.category(c) != "Cf").split())


def decimal_value(text):
    text = re.sub(r"^(?:RM|MYR|IRR|\$)\s*", "", clean(text), flags=re.I)
    if not re.fullmatch(NUMBER, text):
        raise ValueError(f"Invalid monetary value: {text!r}")
    return Decimal(text.replace(",", ""))


@dataclass(frozen=True)
class Prediction:
    value: str | None
    status: str
    evidence: str | None


def extract_total(ocr_text):
    lines = [text for raw in ocr_text.splitlines() if (text := clean(raw))]
    candidates = []
    seen_label = None
    for i, line in enumerate(lines):
        if SKIP.search(line):
            continue
        strong = STRONG.search(line)
        label = strong or PLAIN.search(line)
        if not label:
            continue
        seen_label = line
        amounts = AMOUNT.findall(line[label.end():]) or AMOUNT.findall(line[:label.start()])
        evidence = line
        same_line = bool(amounts)
        if not amounts and i + 1 < len(lines):
            following = lines[i + 1]
            if re.fullmatch(r"(?:RM|MYR|IRR|ریال)?\s*" + NUMBER + r"\s*(?:RM|MYR|IRR|ریال)?", following, re.I):
                amounts = AMOUNT.findall(following)
                evidence = f"{line} | {following}"
        if amounts:
            candidates.append((bool(strong), same_line, i, amounts[-1], evidence))
    if not candidates:
        return Prediction(None, "amount_unreadable" if seen_label else "no_total_label", seen_label)
    _, _, _, amount, evidence = max(candidates)
    return Prediction(str(decimal_value(amount)), "extracted", evidence)
