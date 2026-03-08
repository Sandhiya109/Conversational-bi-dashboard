import streamlit as st
import pandas as pd
from sklearn.cluster import KMeans

st.set_page_config(page_title="Conversational BI Platform with File Comparison", layout="wide")

st.title("📊 Conversational BI Platform with File Comparison")

# ================= SIDEBAR FILE UPLOAD =================
st.sidebar.header("📂 Upload Data Files")

file1 = st.sidebar.file_uploader("Upload File 1", type=["csv"])
file2 = st.sidebar.file_uploader("Upload File 2 (Optional)", type=["csv"])

# =========================================================
# ================= MAIN LOGIC START ======================
# =========================================================

if file1 is not None:

    df1 = pd.read_csv(file1)

    required_columns = ["Month", "Region", "Product", "Sales", "Profit"]

    if not all(col in df1.columns for col in required_columns):
        st.error("File must contain: Month, Region, Product, Sales, Profit")
        st.stop()

    # ================= SIDEBAR FILTERS =================
    st.sidebar.header("🔎 Filters")

    region_list = ["All"] + sorted(df1["Region"].unique())
    selected_region = st.sidebar.selectbox("Select Region", region_list)

    product_list = ["All"] + sorted(df1["Product"].unique())
    selected_product = st.sidebar.selectbox("Select Product", product_list)

    # Apply Filters to File 1
    filtered_df1 = df1.copy()

    if selected_region != "All":
        filtered_df1 = filtered_df1[filtered_df1["Region"] == selected_region]

    if selected_product != "All":
        filtered_df1 = filtered_df1[filtered_df1["Product"] == selected_product]

    # ================= BUSINESS OVERVIEW =================
    st.subheader("📊 Business Overview (File 1)")

    total_sales_1 = filtered_df1["Sales"].sum()
    total_profit_1 = filtered_df1["Profit"].sum()

    col1, col2 = st.columns(2)

    col1.metric("Total Sales", f"{total_sales_1:,.2f}")
    col2.metric("Total Profit", f"{total_profit_1:,.2f}")

    st.subheader("📈 Sales Trend")
    st.line_chart(filtered_df1.set_index("Month")["Sales"])

    st.subheader("📁 Data Preview")
    st.dataframe(filtered_df1.head(200))

    # =====================================================
    # ================= FILE 2 COMPARISON =================
    # =====================================================

    if file2 is not None:

        df2 = pd.read_csv(file2)

        if not all(col in df2.columns for col in required_columns):
            st.error("File 2 must contain: Month, Region, Product, Sales, Profit")
            st.stop()

        st.success("✅ Both files uploaded successfully")

        # Apply same filters to File 2
        filtered_df2 = df2.copy()

        if selected_region != "All":
            filtered_df2 = filtered_df2[filtered_df2["Region"] == selected_region]

        if selected_product != "All":
            filtered_df2 = filtered_df2[filtered_df2["Product"] == selected_product]

        st.subheader("📊 Sales Comparison Overview")

        total_sales_2 = filtered_df2["Sales"].sum()
        total_profit_2 = filtered_df2["Profit"].sum()

        # Growth Calculations
        sales_growth = 0
        profit_growth = 0

        if total_sales_1 != 0:
            sales_growth = ((total_sales_2 - total_sales_1) / total_sales_1) * 100

        if total_profit_1 != 0:
            profit_growth = ((total_profit_2 - total_profit_1) / total_profit_1) * 100

        # KPI Row 1 - Sales
        c1, c2, c3 = st.columns(3)

        c1.metric("Sales (File 1)", f"{total_sales_1:,.2f}")
        c2.metric("Sales (File 2)", f"{total_sales_2:,.2f}")
        c3.metric("Sales Growth %", f"{sales_growth:.2f}%", delta=f"{sales_growth:.2f}%")

        # KPI Row 2 - Profit
        c4, c5, c6 = st.columns(3)

        c4.metric("Profit (File 1)", f"{total_profit_1:,.2f}")
        c5.metric("Profit (File 2)", f"{total_profit_2:,.2f}")
        c6.metric("Profit Growth %", f"{profit_growth:.2f}%", delta=f"{profit_growth:.2f}%")

        # ================= REGION-WISE COMPARISON =================
        st.subheader("🌍 Region-wise Comparison")

        region1 = filtered_df1.groupby("Region")["Sales"].sum()
        region2 = filtered_df2.groupby("Region")["Sales"].sum()

        region_compare = pd.concat([region1, region2], axis=1)
        region_compare.columns = ["File1", "File2"]
        region_compare = region_compare.fillna(0)

        st.bar_chart(region_compare)

    # =====================================================
    # ================= CHAT INTERACTION ==================
    # =====================================================

    st.subheader("💬 Ask Questions About Your Data")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_input = st.chat_input("Ask about sales, profit, or comparison...")

    if user_input:

        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.write(user_input)

        question = user_input.lower()
        response = ""

        if "total sales" in question:
            response = f"Total Sales (File 1) is {total_sales_1:,.2f}"

        elif "total profit" in question:
            response = f"Total Profit (File 1) is {total_profit_1:,.2f}"

        elif "sales trend" in question:
            st.line_chart(filtered_df1.set_index("Month")["Sales"])
            response = "Showing sales trend 👇"

        elif "compare sales" in question and file2 is not None:
            response = f"File1 Sales: {total_sales_1:,.2f} | File2 Sales: {total_sales_2:,.2f} | Growth: {sales_growth:.2f}%"

        else:
            response = "You can ask about total sales, profit, sales trend or compare sales."

        st.session_state.messages.append({"role": "assistant", "content": response})

        with st.chat_message("assistant"):
            st.write(response)

else:
    st.info("👆 Please upload at least one CSV file to begin.")