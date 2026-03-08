import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from io import BytesIO
import numpy as np

# ================= PAGE CONFIG =================
st.set_page_config(page_title="AI BI Platform", layout="wide")

# ================= LOGIN =================
USERNAME = "admin"
PASSWORD = "1234"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

def login():
    st.title("🔐 AI Business Intelligence Login")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if user == USERNAME and pwd == PASSWORD:
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Invalid Credentials ❌")

if not st.session_state.logged_in:
    login()
    st.stop()

# ================= TITLE =================
st.title("📊 Professional Sales Comparison Dashboard")

# ================= SIDEBAR =================
st.sidebar.header("📂 Upload CSV Files")
file1 = st.sidebar.file_uploader("Upload File 1", type=["csv"])
file2 = st.sidebar.file_uploader("Upload File 2", type=["csv"])

# =====================================================
if file1 and file2:

    df1 = pd.read_csv(file1)
    df2 = pd.read_csv(file2)

    required_cols = ["Month", "Region", "Product", "Sales", "Profit"]

    if not all(col in df1.columns for col in required_cols):
        st.error("File 1 missing required columns")
        st.stop()

    if not all(col in df2.columns for col in required_cols):
        st.error("File 2 missing required columns")
        st.stop()

    st.success("Both files uploaded successfully ✅")

    # ================= CALCULATIONS =================
    sales1 = df1["Sales"].sum()
    sales2 = df2["Sales"].sum()

    profit1 = df1["Profit"].sum()
    profit2 = df2["Profit"].sum()

    sales_growth = ((sales2 - sales1) / sales1) * 100 if sales1 != 0 else 0
    profit_growth = ((profit2 - profit1) / profit1) * 100 if profit1 != 0 else 0

    st.markdown("## 📊 Sales Comparison Overview")

    c1, c2, c3 = st.columns(3)
    c1.metric("Sales (File 1)", f"{sales1:,.2f}")
    c2.metric("Sales (File 2)", f"{sales2:,.2f}")
    c3.metric("Sales Growth %", f"{sales_growth:,.2f}%")

    c4, c5, c6 = st.columns(3)
    c4.metric("Profit (File 1)", f"{profit1:,.2f}")
    c5.metric("Profit (File 2)", f"{profit2:,.2f}")
    c6.metric("Profit Growth %", f"{profit_growth:,.2f}%")

    st.markdown("---")

    # ================= REGION COMPARISON =================
    st.markdown("## 🌍 Region-wise Comparison")

    region1 = df1.groupby("Region")["Sales"].sum()
    region2 = df2.groupby("Region")["Sales"].sum()

    fig, ax = plt.subplots()
    x = np.arange(len(region1.index))
    width = 0.35

    ax.bar(x - width/2, region1.values, width, label="File 1")
    ax.bar(x + width/2, region2.reindex(region1.index, fill_value=0).values, width, label="File 2")

    ax.set_xticks(x)
    ax.set_xticklabels(region1.index)
    ax.legend()
    st.pyplot(fig)

    st.markdown("---")

    # ================= PIE CHART =================
    st.markdown("## 📦 Product Distribution (File 2)")

    product_sales = df2.groupby("Product")["Sales"].sum()

    fig2, ax2 = plt.subplots()
    ax2.pie(product_sales, labels=product_sales.index, autopct="%1.1f%%")
    ax2.axis("equal")
    st.pyplot(fig2)

    st.markdown("---")

    # =====================================================
    # ================= ASK YOUR DATA =====================
    # =====================================================

    st.markdown("## 🤖 Ask Your Data")

    question = st.text_input("Ask something like: total sales, total profit, best region, best product")

    if question:

        question = question.lower()

        if "total sales" in question:
            st.success(f"Total Sales in File 2: {sales2:,.2f}")

        elif "total profit" in question:
            st.success(f"Total Profit in File 2: {profit2:,.2f}")

        elif "best region" in question:
            best_region = region2.idxmax()
            st.success(f"Best Performing Region: {best_region}")

        elif "best product" in question:
            best_product = product_sales.idxmax()
            st.success(f"Best Performing Product: {best_product}")

        else:
            st.warning("Question not recognized. Try: total sales, total profit, best region, best product")

    st.markdown("---")

    # =====================================================
    # ============== PROFESSIONAL IMAGE EXPORT ============
    # =====================================================

    st.markdown("## 🖼 Export Dashboard Image")

    if st.button("Generate Professional Dashboard Image"):

        fig = plt.figure(figsize=(18, 10))
        fig.patch.set_facecolor('#0B1C2D')

        fig.text(0.5, 0.95, "SALES COMPARISON DASHBOARD",
                 ha='center', fontsize=22, color='white', weight='bold')

        fig.text(0.1, 0.85, f"Sales 1\n{sales1:,.0f}",
                 fontsize=16, color='white', bbox=dict(facecolor='#1f77b4'))
        fig.text(0.3, 0.85, f"Sales 2\n{sales2:,.0f}",
                 fontsize=16, color='white', bbox=dict(facecolor='#1f77b4'))
        fig.text(0.5, 0.85, f"Growth\n{sales_growth:,.1f}%",
                 fontsize=16, color='white', bbox=dict(facecolor='#1f77b4'))

        ax1 = fig.add_axes([0.05, 0.45, 0.4, 0.3])
        ax1.bar(region1.index, region1.values)
        ax1.set_title("Region Sales - File 1")
        ax1.tick_params(axis='x', rotation=45)

        ax2 = fig.add_axes([0.55, 0.45, 0.35, 0.3])
        ax2.bar(region2.index, region2.values)
        ax2.set_title("Region Sales - File 2")
        ax2.tick_params(axis='x', rotation=45)

        ax3 = fig.add_axes([0.3, 0.1, 0.4, 0.25])
        ax3.pie(product_sales, labels=product_sales.index, autopct="%1.1f%%")
        ax3.set_title("Product Distribution")

        buffer = BytesIO()
        plt.savefig(buffer, format="png", bbox_inches='tight', dpi=300)
        buffer.seek(0)
        plt.close(fig)

        st.download_button(
            label="Download Dashboard Image",
            data=buffer,
            file_name="sales_dashboard.png",
            mime="image/png"
        )