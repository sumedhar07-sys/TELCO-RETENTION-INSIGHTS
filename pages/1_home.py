import streamlit as st
import pandas as pd

st.title("🏠 Project Overview")
    
st.markdown("""
### ChurnGuard Analytics: Telco Retention Insights
Telecom companies lose **20–30%** of customers annually due to churn. Many companies struggle to identify at-risk customers because of complex customer transaction data and lack of proactive retention strategies.

This platform analyzes Customer Churn data to identify patterns based on tenure, billing behavior, service usage, and contract types. The final system provides actionable retention insights to reduce churn by identifying high-risk customer segments.
""")

st.divider()

if "df" not in st.session_state or st.session_state.df is None:
    st.warning("⚠️ Data is not loaded from the database. Please try logging out and logging in again.")
else:
    df = st.session_state.df
    st.subheader("Key Analytics Metrics")
    
    # Calculate Metrics
    try:
        total_customers = len(df)
        churn_customers = len(df[df['Churn'] == 1])
        churn_rate = (churn_customers / total_customers) * 100 if total_customers > 0 else 0
        avg_monthly_charges = df['MonthlyCharges'].mean()
        avg_tenure = df['tenure'].mean()
        
        # High Risk Customers heuristic: Month-to-month contract & tenure < 12
        high_risk_condition = (df['Contract'] == 'Month-to-month') & (df['tenure'] < 12)
        high_risk_customers = len(df[high_risk_condition])
        
        # Revenue Loss Estimator
        # revenue_lost = df[df['Churn'] == 1 ]['MonthlyCharges'].sum()
        revenue_lost = (df[df['Churn'] == 1]['MonthlyCharges'] * df[df['Churn'] == 1]['tenure']).sum()

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Customers", f"{total_customers:,}")
        col2.metric("Churn Rate", f"{churn_rate:.2f}%", f"{churn_customers} Churned", delta_color="inverse")
        col3.metric("High Risk Customers", f"{high_risk_customers:,}")
        
        col4, col5, col6 = st.columns(3)
        col4.metric("Avg Monthly Charges", f"${avg_monthly_charges:.2f}")
        col5.metric("Average Tenure", f"{avg_tenure:.1f} months")
        col6.metric("Estimated Revenue Lost", f"${revenue_lost:,.2f}", "Due to Churn", delta_color="inverse")
        st.subheader("Top Customers Likely to Churn")

        top_risk_customers = df.sort_values(by="Risk_Score", ascending=False).head(10)

        st.dataframe(
            top_risk_customers[[
                "customerID",
                "tenure",
                "MonthlyCharges",
                "Risk_Score"
            ]]
        )
    except Exception as e:
        st.error(f"Error calculating metrics. Ensure the dataset has the correct columns. Details: {e}")

st.divider()
st.page_link("pages/2_dashboard.py", label="Go to Analytics Dashboard ➡", icon="📊")
st.page_link("pages/3_risk_calculator.py", label="Try the Risk Calculator ➡", icon="🧮")
