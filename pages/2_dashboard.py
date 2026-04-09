import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pipeline

st.title("📊 Churn Analytics Dashboard")

# Database Refresh
col_title, col_refresh = st.columns([3, 1])
with col_title:
    st.markdown("### Real-Time Telco Metrics")
with col_refresh:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄 Refresh Data", use_container_width=True):
        with st.spinner("Fetching latest data from MySQL..."):
            df = pipeline.load_cleaned_data()
            if df is not None:
                st.session_state.df = df
                st.success("Data refreshed!")

if "df" not in st.session_state or st.session_state.df is None:
    st.warning("⚠️ Data is not loaded. Please log in again to establish a database connection.")
    st.stop()

df = st.session_state.df

st.divider()

# Advanced Feature: Download dashboard insights button (CSV of summary)
@st.cache_data
def convert_df(df):
    return df.to_csv(index=False).encode('utf-8')

st.download_button(
    label="Export Cleaned Dataset CSV",
    data=convert_df(df),
    file_name='cleaned_telco_churn.csv',
    mime='text/csv',
)


# Validate Required Columns
required_cols = [
    'customerID', 'gender', 'SeniorCitizen', 'Partner', 'Dependents', 
    'tenure', 'PhoneService', 'InternetService', 'Contract', 
    'MonthlyCharges', 'TotalCharges', 'Churn', 'Risk_Score', 'Customer_Segment'
]
missing_cols = [c for c in required_cols if c not in df.columns]
if missing_cols:
    st.warning(f"Dataset is missing required columns from pipeline: {missing_cols}")


# --- Charts ---
st.subheader("Visualizations")
col1, col2 = st.columns(2)

# 1. Churn Rate KPI indicator
with col1:
    churn_rate = (len(df[df['Churn'] == 'Yes']) / len(df)) * 100 if len(df) > 0 else 0
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = churn_rate,
        title = {'text': "Churn Rate (%)"},
        gauge = {'axis': {'range': [None, 100]},
                 'bar': {'color': "#0B2046"},
                 'steps': [
                     {'range': [0, 15], 'color': "lightgreen"},
                     {'range': [15, 30], 'color': "yellow"},
                     {'range': [30, 100], 'color': "salmon"}]
                }
    ))
    fig_gauge.update_layout(height=300)
    st.plotly_chart(fig_gauge, use_container_width=True)

# 2. Pie Chart - Risk Distribution (Using Engineered feature Customer_Segment)
with col2:
    risk_counts = df[df['Customer_Segment'] != "Already Churned"]['Customer_Segment'].value_counts().reset_index()
    risk_counts.columns = ['Customer Segment', 'Count']
    fig_pie = px.pie(risk_counts, values='Count', names='Customer Segment', title="Risk Segment Distribution (Active)",
                     color='Customer Segment', color_discrete_map={"High":"#d62728", "Medium":"#ff7f0e", "Low":"#2ca02c"})
    fig_pie.update_layout(height=300)
    st.plotly_chart(fig_pie, use_container_width=True)

col3, col4 = st.columns(2)

# 3. Bar Chart – Churn by Contract Type
with col3:
    contract_churn = df.groupby(['Contract', 'Churn']).size().reset_index(name='Count')
    fig_bar = px.bar(contract_churn, x='Contract', y='Count', color='Churn', title="Churn by Contract Type", barmode='group')
    fig_bar.update_layout(height=350)
    st.plotly_chart(fig_bar, use_container_width=True)

# 4. Histogram – Tenure Distribution (Using new Engineered Tenure_Group if preferred, but histogram uses continuous tenure)
with col4:
    fig_hist = px.histogram(df, x='tenure', color='Churn', title="Tenure Distribution", nbins=20, barmode='overlay', opacity=0.7)
    fig_hist.update_layout(height=350)
    st.plotly_chart(fig_hist, use_container_width=True)

col5, col6 = st.columns(2)

# 5. Scatter Plot – Monthly Charges vs Churn
with col5:
    fig_scatter = px.box(df, x='Churn', y='MonthlyCharges', color='Churn', title="Monthly Charges vs Churn")
    fig_scatter.update_layout(height=350)
    st.plotly_chart(fig_scatter, use_container_width=True)

# 6. Heatmap – Service Usage vs Churn
with col6:
    service_cols = [c for c in ['PhoneService', 'InternetService', 'MultipleLines', 'OnlineSecurity'] if c in df.columns]
    if 'InternetService' in df.columns:
        cross_tab = pd.crosstab(df['InternetService'], df['Churn'], normalize='index') * 100
        fig_heat = px.imshow(cross_tab, text_auto=".1f", aspect="auto", title="Internet Service vs Churn Rate %")
        fig_heat.update_layout(height=350)
        st.plotly_chart(fig_heat, use_container_width=True)


