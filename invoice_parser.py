import pdfplumber
import re

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text


def parse_invoice(text: str) -> dict:
    data = {
        "utility_type": "electric",
        "vendor": "",
        "account_number": "",
        "service_address": "",
        "period_start": "",
        "period_end": "",
        "usage": 0,
        "usage_unit": "kWh",
        "total_amount": 0
    }

    vendor_match = re.search(r"(Con Edison|National Grid|NYPA|DEP)", text, re.IGNORECASE)
    if vendor_match:
        data["vendor"] = vendor_match.group(1)

    account_match = re.search(r"Account Number[:\s]+([\d\-]+)", text)
    if account_match:
        data["account_number"] = account_match.group(1)

    usage_match = re.search(r"([\d,]+)\s*kWh", text)
    if usage_match:
        data["usage"] = float(usage_match.group(1).replace(",", ""))

    amount_match = re.search(r"Total amount due\s*\$([\d,]+\.\d{2})", text, re.IGNORECASE)
    if amount_match:
        data["total_amount"] = float(amount_match.group(1).replace(",", ""))

    period_match = re.search(
        r"Billing period:\s*(\w+\s+\d{1,2},\s+\d{4})\s*to\s*(\w+\s+\d{1,2},\s+\d{4})",
        text,
        re.IGNORECASE
    )
    if period_match:
        data["period_start"] = period_match.group(1)
        data["period_end"] = period_match.group(2)

    return data