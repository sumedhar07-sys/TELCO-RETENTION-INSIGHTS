import streamlit as st
import pandas as pd
from io import BytesIO
from reportlab.pdfgen import canvas
import smtplib
from email.mime.text import MIMEText

st.title("🛠️ Retention Action Hub")

if "df" not in st.session_state or st.session_state.df is None:
    st.warning("⚠️ Data is not loaded. Please log in again to establish a database connection.")
    st.stop()

df = st.session_state.df

# Filter high-risk customers
st.markdown("### High-Risk Customer Queue")

if 'RiskCategory' not in df.columns:
    st.warning("Risk calculation module hasn't run on this dataset yet.")
    st.stop()

high_risk_df = df[(df['RiskCategory'] == 'High') & (df['Churn'] != 'Yes')]

if len(high_risk_df) == 0:
    st.success("No High-Risk customers identified at the moment!")
else:
    st.dataframe(high_risk_df[['customerID', 'Contract', 'tenure', 'MonthlyCharges', 'InternetService']].head(10))

    st.divider()
    
    col1, col2 = st.columns(2)
    
    # PDF Export Function
    def create_pdf(df_subset):
        buffer = BytesIO()
        p = canvas.Canvas(buffer)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(100, 800, "ChurnGuard High-Risk Customer Report")
        
        p.setFont("Helvetica", 12)
        y = 750
        for i, row in df_subset.head(20).iterrows():
            customer_str = f"ID: {row['customerID']} | Tenure: {row['tenure']}m | Charges: ${row['MonthlyCharges']} | Contract: {row['Contract']}"
            p.drawString(100, y, customer_str)
            y -= 25
            if y < 100:
                p.showPage()
                y = 800
        p.save()
        buffer.seek(0)
        return buffer

    with col1:
        st.subheader("📄 Export Report")
        pdf_data = create_pdf(high_risk_df)
        st.download_button(
            label="Download PDF Report",
            data=pdf_data,
            file_name="retention_report.pdf",
            mime="application/pdf"
        )
        
    with col2:
        st.subheader("✉️ Retention Email Simulation")
        with st.form("email_sim_form"):
            selected_id = st.selectbox("Select Customer ID", high_risk_df['customerID'].head(10).tolist())
            email_template = st.text_area("Email Content", "Hello, we noticed your contract is ending soon. We'd like to offer you a 10% discount on renewal.")
            submitted_email = st.form_submit_button("Simulate Send Email")
            
            if submitted_email:
                # Simulating Email Send
                st.success(f"Simulation: Email sent to customer {selected_id} successfully!")

    st.divider()
    
    st.subheader("📝 Internal Team Notes")
    if "team_notes" not in st.session_state:
        st.session_state.team_notes = []
        
    with st.form("notes_form", clear_on_submit=True):
        new_note = st.text_area("Add note about retention operations...")
        submit_note = st.form_submit_button("Add Note")
        if submit_note and new_note:
            st.session_state.team_notes.append(new_note)
            
    if st.session_state.team_notes:
        for idx, note in enumerate(reversed(st.session_state.team_notes)):
            st.info(f"Team Note {len(st.session_state.team_notes) - idx}: {note}")
