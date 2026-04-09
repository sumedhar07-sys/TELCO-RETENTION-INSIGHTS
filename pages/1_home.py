import streamlit as st
import pandas as pd

st.title("🏠 Project Overview")
    
st.markdown("""
### ChurnGuard Analytics: Telco Retention Insights
Telecom companies lose **20–30%** of customers annually due to churn. Many companies struggle to identify at-risk customers because of complex customer transaction data and lack of proactive retention strategies.

This platform analyzes Customer Churn data to identify patterns based on tenure, billing behavior, service usage, and contract types. The final system provides actionable retention insights to reduce churn by identifying high-risk customer segments.
""")

st.divider()

@st.cache_data(show_spinner=False)
def calculate_metrics(df):
    total_customers = len(df)
    # Handle both 'Yes'/1 formats for Churn
    churn_mask = (df['Churn'] == 1) | (df['Churn'] == 'Yes')
    churn_customers = len(df[churn_mask])
    churn_rate = (churn_customers / total_customers) * 100 if total_customers > 0 else 0
    avg_monthly_charges = df['MonthlyCharges'].mean()
    avg_tenure = df['tenure'].mean()
    
    # High Risk Customers heuristic
    high_risk_condition = (df['Contract'] == 'Month-to-month') & (df['tenure'] < 12)
    high_risk_customers = len(df[high_risk_condition])
    
    # Revenue Loss Estimator
    churned_df = df[churn_mask]
    revenue_lost = (pd.to_numeric(churned_df['MonthlyCharges'], errors='coerce') * pd.to_numeric(churned_df['tenure'], errors='coerce')).sum()
    
    return total_customers, churn_customers, churn_rate, avg_monthly_charges, avg_tenure, high_risk_customers, revenue_lost

if "df" not in st.session_state or st.session_state.df is None:
    st.warning("⚠️ Data is not loaded from database. Please restart the app.")
else:
    df = st.session_state.df
    st.subheader("Key Analytics Metrics")
    
    try:
        metrics = calculate_metrics(df)
        total_customers, churn_customers, churn_rate, avg_monthly_charges, avg_tenure, high_risk_customers, revenue_lost = metrics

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

        event = st.dataframe(
            top_risk_customers[[
                "customerID",
                "tenure",
                "MonthlyCharges",
                "Risk_Score"
            ]],
            column_config={
                "customerID": st.column_config.TextColumn("Customer ID", help="Unique ID identifier"),
                "tenure": st.column_config.NumberColumn("Tenure (mos)", format="%d"),
                "MonthlyCharges": st.column_config.NumberColumn("Monthly Charges", format="$%.2f"),
                "Risk_Score": st.column_config.ProgressColumn("Risk Score", format="%.1f", min_value=0, max_value=100)
            },
            hide_index=True,
            use_container_width=True,
            on_select="rerun",
            selection_mode="single-row"
        )
        
        if hasattr(event, "selection") and len(event.selection.rows) > 0:
            selected_idx = event.selection.rows[0]
            selected_customer = top_risk_customers.iloc[selected_idx]
            st.markdown(f"#### 🔍 Detailed View: {selected_customer['customerID']}")
            # Display additional details
            detail_col1, detail_col2, detail_col3, detail_col4 = st.columns(4)
            detail_col1.metric("Risk Category", selected_customer.get("RiskCategory", "N/A"))
            detail_col2.metric("Contract", selected_customer.get("Contract", "N/A"))
            detail_col3.metric("Internet", selected_customer.get("InternetService", "N/A"))
            detail_col4.metric("Total Charges", f"${selected_customer.get('TotalCharges', 0):.2f}")
    except Exception as e:
        st.error(f"Error calculating metrics. Ensure the dataset has the correct columns. Details: {e}")

st.divider()
st.page_link("pages/2_dashboard.py", label="Go to Analytics Dashboard ➡", icon="📊")
