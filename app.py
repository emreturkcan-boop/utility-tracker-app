import streamlit as st
import pandas as pd

from invoice_parser import extract_text_from_pdf, parse_invoice
from storage import init_db, insert_invoice, load_invoices

st.set_page_config(page_title="Utility Tracker", layout="wide")

init_db()

st.title("Utility Tracking App")

uploaded_file = st.file_uploader("Upload utility invoice (PDF)", type=["pdf"])

if uploaded_file:
    text = extract_text_from_pdf(uploaded_file)
    parsed = parse_invoice(text)

    st.subheader("Extracted invoice data (edit if needed)")
    with st.form("invoice_form"):
        utility_type = st.selectbox("Utility Type", ["electric", "gas", "water"], index=0)
        vendor = st.text_input("Vendor", parsed["vendor"])
        account_number = st.text_input("Account Number", parsed["account_number"])
        service_address = st.text_input("Service Address", parsed["service_address"])
        period_start = st.text_input("Period Start", parsed["period_start"])
        period_end = st.text_input("Period End", parsed["period_end"])
        usage = st.number_input("Usage", value=float(parsed["usage"]))
        usage_unit = st.text_input("Usage Unit", parsed["usage_unit"])
        total_amount = st.number_input("Total Amount ($)", value=float(parsed["total_amount"]))

        submitted = st.form_submit_button("Save Invoice")

        if submitted:
            insert_invoice({
                "utility_type": utility_type,
                "vendor": vendor,
                "account_number": account_number,
                "service_address": service_address,
                "period_start": period_start,
                "period_end": period_end,
                "usage": usage,
                "usage_unit": usage_unit,
                "total_amount": total_amount
            })
            st.success("Invoice saved")

st.subheader("Monthly Breakdown")
df = load_invoices()

if not df.empty:
    df["period_start"] = pd.to_datetime(df["period_start"], errors="coerce")
    df["month"] = df["period_start"].dt.to_period("M").astype(str)
    df["unit_price"] = df["total_amount"] / df["usage"]

    monthly = df.groupby("month").agg(
        total_usage=("usage", "sum"),
        total_cost=("total_amount", "sum"),
        avg_unit_price=("unit_price", "mean")
    ).reset_index()

    st.dataframe(monthly, use_container_width=True)
    st.line_chart(monthly.set_index("month")[["total_usage", "total_cost"]])
else:
    st.info("No invoices uploaded yet.")