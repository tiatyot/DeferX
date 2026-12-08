import streamlit as st
import pandas as pd
import calendar
from datetime import timedelta
from io import BytesIO
from dateutil.parser import parse
import re
from decimal import Decimal, getcontext

# high precision
getcontext().prec = 28

st.set_page_config(page_title="Usage Allocation Generator", layout="wide")
st.title("📊 Monthly Usage Allocation COGS Journal Generator")

# ----------------------------
# 📌 Sample Template Function
# ----------------------------
def create_template():
    columns = [
        "Journal Month","Company Name","Invoice Number","Invoice Date",
        "Reference","Description","Net","Billing Cycle",
        "Account","Account Code","Start Date","End Date"
    ]

    sample_data = [{
        "Journal Month": "Jan-26",
        "Company Name": "ABC Sdn Bhd",
        "Invoice Number": "INV001",
        "Invoice Date": "01/01/2026",
        "Reference": "Subscription",
        "Description": "Service period 01/01/2026 - 31/01/2026",
        "Net": 1000,
        "Billing Cycle": "Monthly",
        "Account": "COGS",
        "Account Code": "70000",
        "Start Date": "01/01/2026",
        "End Date": "31/01/2026"
    }]

    buffer = BytesIO()
    pd.DataFrame(sample_data, columns=columns).to_csv(buffer, index=False)
    buffer.seek(0)
    return buffer

st.subheader("📄 Sample Template")
st.download_button("⬇️ Download Sample Template", create_template(), "journal_template.csv")

st.divider()

uploaded_file = st.file_uploader("Upload the invoice CSV file", type=["csv"])

# ----------------------------
# Helpers
# ----------------------------
def try_parse_date(x):
    try:
        return parse(str(x), dayfirst=True)
    except:
        return pd.NaT

def safe_decimal(x):
    try:
        return Decimal(str(x).replace(",", "").strip())
    except:
        return None

def adjust_account_code(code):
    try:
        m = re.match(r"(\d+)(.*)", str(code))
        if m:
            return f"{int(m.group(1)) - 45000}{m.group(2)}"
        return code
    except:
        return code

# ----------------------------
# Main Logic
# ----------------------------
if uploaded_file:
    df = pd.read_csv(uploaded_file)
    df.columns = df.columns.str.strip()

    # --- Raw total BEFORE cleaning (float display only) ---
    raw_total_net = pd.to_numeric(df["Net"], errors="coerce").sum()

    required_columns = [
        "Start Date","End Date","Net","Invoice Number",
        "Journal Month","Account Code"
    ]

    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        st.error(f"Missing required column(s): {', '.join(missing)}")
        st.stop()

    df["Start Date"] = df["Start Date"].apply(try_parse_date)
    df["End Date"] = df["End Date"].apply(try_parse_date)
    df["Net"] = df["Net"].apply(safe_decimal)

    invalid_dates = df[df["Start Date"].isna() | df["End Date"].isna()]
    if not invalid_dates.empty:
        st.warning(f"⚠️ {len(invalid_dates)} row(s) have invalid dates and will be skipped.")
        st.dataframe(invalid_dates)

    valid_df = df.dropna(subset=["Start Date","End Date","Net"]).copy()

    # --- VALID TOTAL (Decimal accurate) ---
    valid_total_net = sum(valid_df["Net"])

    total_rows = len(df)
    output_rows = []
    completed_rows = 0
    error_log = []

    allocation_total = Decimal("0")

    for index, row in valid_df.iterrows():
        try:
            start_date, end_date, net = row["Start Date"], row["End Date"], row["Net"]

            invoice_number = str(row["Invoice Number"]).strip()
            journal_month = str(row["Journal Month"]).strip()
            account_code = str(row["Account Code"]).strip()

            narration = f"Adjustment for Deferred COGS for {journal_month} for {invoice_number}"

            current = start_date.replace(day=1)
            segments = []

            while current <= end_date:
                last_day = calendar.monthrange(current.year, current.month)[1]
                month_end = current.replace(day=last_day)

                seg_start = max(start_date, current)
                seg_end = min(end_date, month_end)
                days = (seg_end - seg_start).days + 1

                if days > 0:
                    segments.append((month_end, Decimal(days)))

                current = (current + timedelta(days=32)).replace(day=1)

            total_days = sum(d for _, d in segments)
            if total_days == 0:
                raise ValueError("0 usage days")

            cumulative = Decimal("0")

            for i, (date, days) in enumerate(segments):

                raw = (days / total_days) * net

                if i < len(segments) - 1:
                    amount = raw
                    cumulative += amount
                else:
                    amount = net - cumulative  # 🔥 exact balance

                allocation_total += amount

                # SIGN LOGIC
                signed = amount
                if net < 0:
                    if account_code.startswith("7"):
                        signed = abs(amount)
                    elif account_code.startswith("3"):
                        signed = -abs(amount)
                else:
                    if account_code.startswith("7"):
                        signed = -abs(amount)
                    elif account_code.startswith("3"):
                        signed = abs(amount)

                # MAIN ENTRY
                output_rows.append({
                    "*Narration": narration,
                    "*Date": date.strftime("%d-%m-%y"),
                    "Description": narration,
                    "*AccountCode": account_code,
                    "*TaxRate": "Tax Exempt",
                    "*Amount": str(signed),
                    "TrackingName1": "",
                    "TrackingOption1": "",
                    "TrackingName2": "",
                    "TrackingOption2": ""
                })

                # REVERSAL
                if signed != 0:
                    output_rows.append({
                        "*Narration": narration,
                        "*Date": date.strftime("%d-%m-%y"),
                        "Description": narration,
                        "*AccountCode": adjust_account_code(account_code),
                        "*TaxRate": "Tax Exempt",
                        "*Amount": str(-signed),
                        "TrackingName1": "",
                        "TrackingOption1": "",
                        "TrackingName2": "",
                        "TrackingOption2": ""
                    })

            completed_rows += 1

        except Exception as e:
            error_log.append({"Row": index + 1, "Error": str(e)})

    output_df = pd.DataFrame(output_rows)

    # 🔥 CRITICAL FIX: compute processed_total using Decimal
    processed_total = allocation_total

    # ----------------------------
    # Output
    # ----------------------------
    if not output_df.empty:
        st.success("✅ Allocation complete")

        def convert_df(df):
            buffer = BytesIO()
            df.to_csv(buffer, index=False)
            return buffer.getvalue()

        st.download_button(
            "📥 Download Result CSV",
            convert_df(output_df),
            "usage_allocation_output.csv",
            "text/csv"
        )

    # ----------------------------
    # Summary (UNCHANGED STRUCTURE)
    # ----------------------------
    st.info(f"""
📋 **Summary**
- 📄 Total rows: {total_rows}
- ✅ Processed: {completed_rows}
- ❌ Skipped: {total_rows - completed_rows}

💰 **Total Net (Raw Upload):** {raw_total_net:,.2f}
💰 **Total Net (Valid Only):** {valid_total_net}

🧾 **Total Journal Output:** {processed_total}
""")

    if error_log:
        st.subheader("📝 Errors")
        st.dataframe(pd.DataFrame(error_log))
