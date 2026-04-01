import streamlit as st

st.set_page_config(page_title="Tableau Dashboard", layout="wide")
st.title("📈 Tableau Churn Analytics Dashboard")
st.markdown("This page connects directly to the `cleaned_telco_churn` table in MySQL to provide live, dynamic Tableau visualizations.")

st.divider()

st.subheader("Dashboard 1: Churn Risk Dashboard")
st.markdown("Displays: Churn Rate KPI, Churn by Contract Type, Risk Segment Distribution, Tenure Distribution.")

# Tableau dashboard embedding option (iframe placeholder)
# Replace the src with your actual Tableau Public or Tableau Server URL
tableau_dashboard_1 = """
<div style="width: 100%; height: 600px; background-color: #f0f2f6; display: flex; justify-content: center; align-items: center; border: 2px dashed #0B2046; border-radius: 10px; flex-direction: column;">
    <h3 style="color: #0B2046; font-family: 'Helvetica Neue', sans-serif;">Tableau - Churn Risk Dashboard Embed Placeholder</h3>
    <p style="color: #666; font-family: 'Helvetica Neue', sans-serif;">(Insert Tableau Server/Public iframe Embed Code Here)</p>
</div>
"""
st.components.v1.html(tableau_dashboard_1, height=620)

st.divider()

st.subheader("Dashboard 2: Customer Retention Dashboard")
st.markdown("Displays: Revenue Loss Estimation, Monthly Charges vs Churn, Internet Service vs Churn, Customer Segment Analysis.")

# Tableau dashboard embedding option (iframe placeholder)
# Replace the src with your actual Tableau Public or Tableau Server URL
tableau_dashboard_2 = """
<div style="width: 100%; height: 600px; background-color: #f0f2f6; display: flex; justify-content: center; align-items: center; border: 2px dashed #1F77B4; border-radius: 10px; flex-direction: column;">
    <h3 style="color: #1F77B4; font-family: 'Helvetica Neue', sans-serif;">Tableau - Customer Retention Dashboard Embed Placeholder</h3>
    <p style="color: #666; font-family: 'Helvetica Neue', sans-serif;">(Insert Tableau Server/Public iframe Embed Code Here)</p>
</div>
"""
st.components.v1.html(tableau_dashboard_2, height=620)
