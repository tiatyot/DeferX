import streamlit as st
import pandas as pd
from utils import extract_dates
from io import BytesIO

st.title("📅 Extract Start & End Dates")

# ----------------------------
# 📌 Sample Template Function
# ----------------------------
def create_template():
    columns = [
        "Contact",
        "Invoice Number",
        "Invoice Date",
        "Reference",
        "Description",
        "Net (MYR)",
        "Billing Cycle",
        "Account",
        "Account Code"
    ]
    df_template = pd.DataFrame(columns=columns)
    
    buffer = BytesIO()
    df_template.to_csv(buffer, index=False)
    buffer.seek(0)
    return buffer

# ----------------------------
# 📥 Download Template Button
# ----------------------------
st.subheader("📄 Sample Template")

st.download_button(
    label="⬇️ Download Sample Template",
    data=create_template(),
    file_name="sample_template.csv",
    mime="text/csv"
)

st.divider()

# ----------------------------
# 📤 Upload File
# ----------------------------
uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file, encoding="latin1")

    if "Description" not in df.columns:
        st.error("Missing 'Description' column")
        st.stop()

    df[["Start Date", "End Date"]] = df["Description"].apply(extract_dates)

    st.success("Dates extracted successfully!")
    st.dataframe(df)

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Result",
        csv,
        "with_dates.csv",
        "text/csv"
    )
