import streamlit as st

st.set_page_config(page_title="DeferX", layout="wide")

st.title("📊 DeferX Automation Suite")
st.write("""
Welcome to Deferx!

A centralized portal designed to simplify and streamline recurring finance operations.

---

#### 📌**Features Included:**
- 📅 Extract Start & End Dates from Description
- 📊 Usage Allocation COGS Journal Generator
- 📊 Usage Allocation Revenue Journal Generator
- 📂 CSV Splitter (300-row limit)

---
#### 📌**Objective:**

To centralize key processing tools into a single platform and reduce manual effort, repetitive editing,
and the need to navigate across multiple folders and files.

---

#### 📌 **Instructions:**

- Please follow the steps provided on the left panel accordingly.
- Kindly ensure all processed files and supporting data are saved in the **Group Folder: Deferred PL Adjustment** for future reference and record keeping.
- For **Step 1**, please verify the invoice/bill dates carefully. Some invoices may not contain a date. If the date is missing, kindly check with the Billing Team for confirmation.
- For **Step 2**, please select the appropriate option:
  - **A** → COGS Allocation
  - **B** → Revenue Allocation
- After using the **CSV Splitter**, please perform a validation using the **Control Check** file in the folder to ensure the data sequence and records are complete and accurate.


""")
