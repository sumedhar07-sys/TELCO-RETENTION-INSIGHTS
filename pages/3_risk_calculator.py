import streamlit as st
import random

st.title("🧮 Customer Risk Calculator")
st.markdown("Use this sandbox environment to simulate customer profiles and test retention strategies.")

# Create the form
with st.form("risk_calculator_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        contract_type = st.selectbox("Contract Type", ["Month-to-month", "One year", "Two year"])
        internet_service = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"])
        
    with col2:
        tenure = st.number_input("Tenure (months)", min_value=0, max_value=120, value=12)
        monthly_charges = st.number_input("Monthly Charges ($)", min_value=0.0, max_value=200.0, value=50.0)
        
    st.divider()
    submit_button = st.form_submit_button(" Predict Risk ", use_container_width=True)

if submit_button:
    # Heuristic Prediction Algorithm
    base_risk = 15.0
    
    # Contract impact
    if contract_type == "Month-to-month": base_risk += 35.0
    elif contract_type == "One year": base_risk += 10.0
    
    # Internet impact
    if internet_service == "Fiber optic": base_risk += 15.0
    
    # Tenure impact
    if tenure < 6: base_risk += 20.0
    elif tenure < 12: base_risk += 10.0
    elif tenure > 60: base_risk -= 15.0
    
    # Charges impact
    if monthly_charges > 80: base_risk += 10.0
    
    # Random deviation for realism
    base_risk += random.uniform(-5.0, 5.0)
    
    # Clamp risk
    final_risk = max(1.0, min(99.0, base_risk))
    
    if final_risk >= 65:
        category = "High Risk"
        color = "red"
        recommendations = [
            "🚨 Offer an immediate contract upgrade discount (10% off for 1 Year).",
            "🚨 Provide a free Tech Support bundle for 3 months.",
            "🚨 Reach out directly via phone call today."
        ]
    elif final_risk >= 35:
        category = "Medium Risk"
        color = "orange"
        recommendations = [
            "⚠️ Send targeted email highlighting loyalty program benefits.",
            "⚠️ Offer a free streaming service trial for 1 month."
        ]
    else:
        category = "Low Risk"
        color = "green"
        recommendations = [
            "✅ Maintain current engagement strategy.",
            "✅ Suggest minor upsell for a new line or device."
        ]
        
    st.markdown("### Prediction Results")
    
    res_col1, res_col2 = st.columns(2)
    with res_col1:
        st.markdown(f"**Risk Percentage:** <span style='font-size:24px; color:{color}; font-weight:bold;'>{final_risk:.1f}%</span>", unsafe_allow_html=True)
    with res_col2:
        st.markdown(f"**Risk Category:** <span style='font-size:24px; color:{color}; font-weight:bold;'>{category}</span>", unsafe_allow_html=True)

    st.markdown("#### Actionable Retention Recommendations")
    for rec in recommendations:
        st.info(rec)
