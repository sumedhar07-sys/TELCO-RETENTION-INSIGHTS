import streamlit as st
import os
import sqlite3

# Set page config
st.set_page_config(
    page_title="ChurnGuard Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS
st.markdown("""
<style>
    /* Metric Cards */
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e0e5ea;
        padding: 5% 5% 5% 10%;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0, 0, 0, 0.05);
    }
    /* Clean headers */
    h1, h2, h3 {
        color: #0B2046;
        font-family: 'Helvetica Neue', sans-serif;
    }
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #0B2046;
    }
    section[data-testid="stSidebar"] * {
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Authentication State
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

# Initialize database
def init_db():
    conn = sqlite3.connect("feedback.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT,
            rating INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def login():
    st.markdown("<h1 style='text-align: center; color: #1f77b4;'>🔒 ChurnGuard Analytics</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Welcome to the Telco Retention Insights Platform.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    col_spacer1, col_form, col_spacer2 = st.columns([1, 2, 1])
    
    with col_form:
        with st.form("login_form"):
            st.subheader("Sign In")
            email = st.text_input("Email", placeholder="admin@telco.com")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            
            st.markdown("<div style='text-align: right;'><a href='#'>Forgot password?</a></div><br>", unsafe_allow_html=True)
            
            col1, col2 = st.columns([1, 1])
            with col1:
                submit = st.form_submit_button("Login 🚀", use_container_width=True)
            with col2:
                demo_login = st.form_submit_button("Demo Login 🎯", use_container_width=True)
                
            if submit or demo_login:
                if demo_login or (email and password):
                    with st.spinner("Authenticating and fetching data from server..."):
                        import pipeline
                        df = pipeline.load_cleaned_data()
                        if df is not None:
                            st.session_state.df = df
                            st.session_state.logged_in = True
                            st.session_state.username = email if email else "Demo User"
                            st.rerun()
                else:
                    st.error("Please enter your credentials or use the Demo Login.")

def logout():
    st.session_state.logged_in = False
    st.session_state.username = ""
    if "df" in st.session_state:
        del st.session_state.df
    st.rerun()

# --- Main Application Logic ---
init_db()

if not st.session_state.logged_in:
    login()
else:
    # Sidebar components
    st.sidebar.markdown(f"<h2>ChurnGuard</h2>", unsafe_allow_html=True)
    st.sidebar.markdown(f"👤 Logged in as: **{st.session_state.username}**")
    if st.sidebar.button("Logout", use_container_width=True):
        logout()
    st.sidebar.markdown("---")
        
    # Navigation definition
    pages = [
        st.Page("pages/1_home.py", title="Home Dashboard", icon="🏠"),
        st.Page("pages/2_dashboard.py", title="Analytics Dashboard", icon="📊"),
        st.Page("pages/3_risk_calculator.py", title="Risk Prediction", icon="🧮"),
        st.Page("pages/4_retention_hub.py", title="Retention Strategy", icon="🛠️"),
        st.Page("pages/5_feedback.py", title="Feedback Collection", icon="📝"),
        st.Page("pages/6_tableau_dashboard.py", title="Tableau Analytics", icon="📈"),
    ]
    
    pg = st.navigation(pages)
    pg.run()
