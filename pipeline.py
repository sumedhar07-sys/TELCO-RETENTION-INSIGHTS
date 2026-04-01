import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import urllib.parse
import streamlit as st

# Default MySQL configuration
DB_HOST = "localhost"
DB_USER = "root"

# Load the database password securely from .streamlit/secrets.toml
# Fallback to an empty string if it's not present there.
DB_PASSWORD = st.secrets.get("DB_PASSWORD", "password_not_found")
DB_NAME = "telco_project"

def get_engine(db_name=DB_NAME):
    """Create a SQLAlchemy engine to connect to MySQL."""
    encoded_password = urllib.parse.quote_plus(DB_PASSWORD)
    connection_url = f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}/{db_name}"
    return create_engine(connection_url)

def check_database_connection():
    """Verify the database connection is available."""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            pass
        return True
    except Exception as e:
        st.warning(f"Database connection warning: {e}. Running in memory-only mode.")
        return False
def calculate_risk_score(row):
    """Heuristic logic to calculate risk score (0-100)."""
    if row.get('Churn') == 'Yes': return 100
    
    score = 15 # Base risk
    if row.get('Contract') == 'Month-to-month': score += 35
    elif row.get('Contract') == 'One year': score += 10
    
    if row.get('InternetService') == 'Fiber optic': score += 15
    
    tenure = row.get('tenure', 0)
    if tenure < 6: score += 20
    elif tenure < 12: score += 10
    elif tenure > 60: score -= 15
    
    if row.get('MonthlyCharges', 0) > 80: score += 10
    
    return max(1, min(99, score))

def get_customer_segment(score):
    if score >= 65: return "High"
    elif score >= 35: return "Medium"
    else: return "Low"

def get_tenure_group(tenure):
    if tenure <= 12: return "0-12 months"
    elif tenure <= 24: return "13-24 months"
    elif tenure <= 48: return "25-48 months"
    elif tenure <= 60: return "49-60 months"
    else: return "60+ months"

def load_cleaned_data():
    """Fetch the cleaned dataset directly from MySQL."""
    db_available = check_database_connection()
    if not db_available:
        st.error("Database connection failed. Unable to fetch data.")
        return None
        
    engine = get_engine()
    try:
        df = pd.read_sql('SELECT * FROM cleaned_telco_churn', con=engine)
        
        # Map user's physical column 'RISK SCORE' to 'Risk_Score' if needed
        if 'RISK SCORE' in df.columns and 'Risk_Score' not in df.columns:
            df['Risk_Score'] = df['RISK SCORE']
            
        # Dynamically create Customer_Segment if it's missing but Risk_Score is available
        if 'Customer_Segment' not in df.columns and 'Risk_Score' in df.columns:
            df['Customer_Segment'] = pd.to_numeric(df['Risk_Score'], errors='coerce').apply(
                lambda x: get_customer_segment(x) if pd.notnull(x) else "Unknown"
            )
            
        # Apply alias to support RiskCategory used in 4_retention_hub.py
        if 'RiskCategory' not in df.columns and 'Customer_Segment' in df.columns:
            df['RiskCategory'] = df['Customer_Segment']
            
        return df
    except Exception as e:
        st.error(f"Error fetching data from MySQL: {e}")
        return None

def run_data_pipeline(raw_df):
    """Executes the full data pipeline from raw DataFrame."""
    db_available = check_database_connection()
    engine = get_engine() if db_available else None
    
    # 1. Store raw dataset in MySQL
    if engine:
        try:
            raw_df.to_sql('telco_raw_data', con=engine, if_exists='append', index=False)
        except Exception as e:
            st.warning(f"Failed to save raw data to MySQL: {e}")
            
    # 2. Python Data Processing
    cleaned_df = raw_df.copy()
    
    # Convert TotalCharges to numeric, coerce errors, fillna with 0
    if 'TotalCharges' in cleaned_df.columns:
        cleaned_df['TotalCharges'] = pd.to_numeric(cleaned_df['TotalCharges'], errors='coerce').fillna(0)
    
    # Feature Engineering
    if 'tenure' in cleaned_df.columns:
        cleaned_df['Tenure_Group'] = cleaned_df['tenure'].apply(get_tenure_group)
        if 'MonthlyCharges' in cleaned_df.columns:
            # Calculate CLV (Customer Lifetime Value)
            cleaned_df['CLV'] = cleaned_df['tenure'] * cleaned_df['MonthlyCharges']
            
    # Risk calculation
    cleaned_df['Risk_Score'] = cleaned_df.apply(calculate_risk_score, axis=1)
    cleaned_df['Customer_Segment'] = cleaned_df['Risk_Score'].apply(get_customer_segment)
    
    # Existing RiskCategory for backward compatibility
    cleaned_df['RiskCategory'] = cleaned_df['Customer_Segment']
    
    # 3. Store cleaned dataset in MySQL
    if engine:
        try:
            cleaned_df.to_sql('cleaned_telco_churn', con=engine, if_exists='append', index=False)
        except Exception as e:
            st.warning(f"Failed to save cleaned data to MySQL: {e}")
            
    return cleaned_df
