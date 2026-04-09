import pandas as pd
import numpy as np
import streamlit as st
import os

def calculate_risk_score(row):
    """Heuristic logic to calculate risk score (0-100)."""
    if row.get('Churn') == 'Yes': return 100
    
    score = 15 # Base risk
    if row.get('Contract') == 'Month-to-month': score += 35
    elif row.get('Contract') == 'One year': score += 10
    
    if row.get('InternetService') == 'Fiber optic': score += 15
    
    tenure = row.get('tenure', 0)
    try:
        tenure = float(tenure)
        if tenure < 6: score += 20
        elif tenure < 12: score += 10
        elif tenure > 60: score -= 15
    except:
        pass
        
    monthly_charges = row.get('MonthlyCharges', 0)
    try:
        if float(monthly_charges) > 80: score += 10
    except:
        pass
    
    return max(1, min(99, score))

def get_customer_segment(score):
    if pd.isna(score): return "Unknown"
    if score >= 65: return "High"
    elif score >= 35: return "Medium"
    else: return "Low"

def get_tenure_group(tenure):
    try:
        tenure = float(tenure)
        if tenure <= 12: return "0-12 months"
        elif tenure <= 24: return "13-24 months"
        elif tenure <= 48: return "25-48 months"
        elif tenure <= 60: return "49-60 months"
        else: return "60+ months"
    except:
        return "Unknown"

def process_dataframe(df):
    """Applies necessary risk models and cleanup to raw dataframe."""
    cleaned_df = df.copy()
    
    # Convert TotalCharges to numeric, coerce errors, fillna with 0
    if 'TotalCharges' in cleaned_df.columns:
        cleaned_df['TotalCharges'] = pd.to_numeric(cleaned_df['TotalCharges'], errors='coerce').fillna(0)
    
    if 'MonthlyCharges' in cleaned_df.columns:
        cleaned_df['MonthlyCharges'] = pd.to_numeric(cleaned_df['MonthlyCharges'], errors='coerce').fillna(0)
        
    if 'tenure' in cleaned_df.columns:
        cleaned_df['tenure'] = pd.to_numeric(cleaned_df['tenure'], errors='coerce').fillna(0)
        cleaned_df['Tenure_Group'] = cleaned_df['tenure'].apply(get_tenure_group)
        if 'MonthlyCharges' in cleaned_df.columns:
            cleaned_df['CLV'] = cleaned_df['tenure'] * cleaned_df['MonthlyCharges']
            
    # Risk calculation
    if 'Risk_Score' not in cleaned_df.columns:
        cleaned_df['Risk_Score'] = cleaned_df.apply(calculate_risk_score, axis=1)
        
    if 'Customer_Segment' not in cleaned_df.columns:
        cleaned_df['Customer_Segment'] = pd.to_numeric(cleaned_df['Risk_Score'], errors='coerce').apply(get_customer_segment)
    
    cleaned_df['RiskCategory'] = cleaned_df['Customer_Segment']
    return cleaned_df

def load_cleaned_data():
    """Fetch the dataset directly from local CSV without MySQL."""
    try:
        # Load from the local file instead of MySQL
        file_path = os.path.join("data", "Telco_Churn_Cleaned (1).csv")
        
        if not os.path.exists(file_path):
            st.error(f"Cannot find data file at {file_path}")
            return None
            
        df = pd.read_csv(file_path)
        
        # Apply transformation logic to guarantee the dataframe has all features
        df = process_dataframe(df)
            
        return df
    except Exception as e:
        st.error(f"Error fetching data from local CSV: {e}")
        return None
