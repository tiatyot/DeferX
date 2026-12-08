import streamlit as st
import pandas as pd
import math
from io import BytesIO
import zipfile

st.title("📂 CSV Splitter (Max 298 rows)")

uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    max_rows = 298
    chunks = math.ceil(len(df) / max_rows)

    st.info(f"Splitting into {chunks} files")

    def to_csv_bytes(data):
        buffer = BytesIO()
        data.to_csv(buffer, index=False)
        buffer.seek(0)
        return buffer

    zip_buffer = BytesIO()

    with zipfile.ZipFile(zip_buffer, "w") as zipf:
        for i in range(chunks):
            chunk = df.iloc[i*max_rows:(i+1)*max_rows]
            csv_bytes = to_csv_bytes(chunk)
            zipf.writestr(f"split_{i+1}.csv", csv_bytes.read())

    zip_buffer.seek(0)

    st.download_button(
        "📦 Download ZIP",
        zip_buffer,
        "split_files.zip",
        "application/zip"
    )