import streamlit as st

st.set_page_config(page_title="Tableau Dashboard", layout="wide")
st.title("📈 Tableau Churn Analytics Dashboard")
st.markdown("This page displays insights powered by the `Telco_Churn_Cleaned (1)` Excel sheet, providing dynamic Tableau visualizations.")

st.divider()

st.subheader("Dashboard 1: Churn Risk Dashboard")
st.components.v1.iframe(
    "https://public.tableau.com/views/Dashboard1_17755218455540/Dashboard1?:showVizHome=no&:embed=true",
    width=1100,
    height=850,
    scrolling=True
)

st.divider()

st.subheader("Dashboard 2: Customer Retention Dashboard")
st.components.v1.iframe(
    "https://public.tableau.com/views/Dashboard2_17755225920430/Dashboard1?:showVizHome=no&:embed=true",
    width=1100,
    height=850,
    scrolling=True
)

st.markdown("<br><br><br>", unsafe_allow_html=True)
st.divider()

st.subheader("Tableau Story")
st.components.v1.iframe(
    "https://public.tableau.com/views/tableau_17755238787420/Story1?:showVizHome=no&:embed=true",
    width=1100,
    height=850,
    scrolling=True
)