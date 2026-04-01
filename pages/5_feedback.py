import streamlit as st
import sqlite3
from datetime import datetime

st.title("📝 Feedback Form")
st.markdown("We value your input! Share your thoughts about the **ChurnGuard Analytics Platform**.")

def save_feedback(name, email, message, rating):
    try:
        conn = sqlite3.connect("feedback.db")
        c = conn.cursor()
        c.execute("INSERT INTO feedback (name, email, message, rating) VALUES (?, ?, ?, ?)",
                  (name, email, message, rating))
        conn.commit()
    except Exception as e:
        st.error(f"Failed to save feedback: {e}")
    finally:
        conn.close()

with st.form("feedback_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name")
    with col2:
        email = st.text_input("Email")
        
    message = st.text_area("Feedback Message", placeholder="What do you think about the dashboard?")
    rating = st.slider("Rating", min_value=1, max_value=5, value=5, step=1)
    
    submit = st.form_submit_button("Submit Feedback", use_container_width=True)
    
    if submit:
        if name and email and message:
            save_feedback(name, email, message, rating)
            st.success("🎉 Thank you! Your feedback has been successfully recorded in our database.")
            st.snow()
        else:
            st.warning("Please fill in all the required fields.")

# Show submitted feedback summary (for demo purposes only)
st.divider()
st.subheader("Recent Feedback")
try:
    conn = sqlite3.connect("feedback.db")
    df_fb = st.dataframe(conn.execute("SELECT name, message, rating FROM feedback ORDER BY id DESC LIMIT 5").fetchall(),
                         column_config={0: "Name", 1: "Message", 2: "Rating (1-5)"})
    conn.close()
except:
    pass
