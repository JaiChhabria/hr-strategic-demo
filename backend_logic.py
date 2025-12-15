import os
import pandas as pd
import numpy as np
import random
from dotenv import load_dotenv

# --- IMPORTS FOR STABLE VERSION ---
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
from langchain.agents import initialize_agent, AgentType, Tool
from langchain.tools import tool

# ---------------------------------------------------------
# 0. SETUP: 6-KEY ROTATION
# ---------------------------------------------------------
def get_random_api_key():
    api_keys = []
    
    # 1. Try Streamlit Secrets (Cloud)
    try:
        import streamlit as st
        if hasattr(st, "secrets") and st.secrets:
            keys = ["GOOGLE_API_KEY"] + [f"GOOGLE_API_KEY_{i}" for i in range(2, 7)]
            for k in keys:
                if k in st.secrets: api_keys.append(st.secrets[k])
    except: pass
    
    # 2. Try Local .env
    if not api_keys:
        load_dotenv()
        keys = [os.getenv("GOOGLE_API_KEY")] + [os.getenv(f"GOOGLE_API_KEY_{i}") for i in range(2, 7)]
        api_keys = [k for k in keys if k]

    if not api_keys: 
        raise ValueError("No API Keys found! Please check your .env file.")
    
    return random.choice(api_keys)

DATA_PATH = "data"

def load_datasets():
    try:
        df_emp = pd.read_csv(f"{DATA_PATH}/employees.csv")
        df_perf = pd.read_csv(f"{DATA_PATH}/performance.csv")
        df_market = pd.read_csv(f"{DATA_PATH}/market_bands.csv")
        
        latest_perf = df_perf[df_perf['Year'] == 2024][['Employee_ID', 'Performance_Rating', 'Flight_Risk']]
        df_master = pd.merge(df_emp, latest_perf, on='Employee_ID', how='left')
        return df_master, df_market
    except: return None, None

# ---------------------------------------------------------
# 1. MERIT OPTIMIZER
# ---------------------------------------------------------
def logic_optimize_merit(budget: int, department: str):
    df, _ = load_datasets()
    dept_df = df[df['Department'] == department].copy()
    
    if dept_df.empty: return f"Error: No employees found in {department}."
    
    dept_df['Merit_Score'] = dept_df['Performance_Rating'] + (1.5 / dept_df['Compa_Ratio'])
    total_score = dept_df['Merit_Score'].sum()
    dept_df['Allocation_Pct'] = dept_df['Merit_Score'] / total_score
    dept_df['Recommended_Raise'] = (dept_df['Allocation_Pct'] * budget).round(0)
    dept_df['Raise_Pct'] = (dept_df['Recommended_Raise'] / dept_df['Salary'] * 100).round(1)
    
    result = dept_df[['Name', 'Role', 'Performance_Rating', 'Compa_Ratio', 'Salary', 'Recommended_Raise', 'Raise_Pct']]
    result = result.sort_values(by='Recommended_Raise', ascending=False)
    avg_raise_high_perf = result[result['Performance_Rating'] >= 4]['Raise_Pct'].mean()
    
    # FIX: Added \n\n before table
    return f"""
### 💡 Allocation Strategy: {department}
This model optimized retention for **High Performers**.
* **Impact:** High performers received an avg increase of **{avg_raise_high_perf:.1f}%**.

**Allocation Table:**

{result.to_markdown(index=False)}
    """

# ---------------------------------------------------------
# 2. EXPANSION SOLVER (TABLE FIX)
# ---------------------------------------------------------
def logic_solve_expansion(role: str, headcount: int, budget_cap: int):
    _, df_market = load_datasets()
    
    band = df_market[df_market['Role'].str.contains(role, case=False, na=False)]
    if band.empty: return f"Error: Role '{role}' not found."
    band = band[band['Level'] == 'Mid'].iloc[0]
    
    cost_na = band['Base_NA'] * headcount
    cost_apac = band['Base_APAC'] * headcount
    
    status_na = "✅ Approved" if cost_na <= budget_cap else "❌ Over Budget"
    status_apac = "✅ Approved" if cost_apac <= budget_cap else "❌ Over Budget"
    
    scenario_data = [
        {"Location": "North America (HQ)", "Total_Cost": f"${cost_na:,}", "Status": status_na},
        {"Location": "APAC (Offshore Hub)", "Total_Cost": f"${cost_apac:,}", "Status": status_apac}
    ]
    df_scenarios = pd.DataFrame(scenario_data)

    rec = "Hire in NA." if cost_na <= budget_cap else "Pivot to APAC."
    if cost_apac > budget_cap: rec = "Reduce headcount."

    # FIX: Added \n\n before table
    return f"""
### 🔮 Expansion Strategy: {headcount}x {role}
**Constraint:** Budget Cap ${budget_cap:,}

**Scenario Analysis:**

{df_scenarios.to_markdown(index=False)}

**💡 Recommendation:** {rec}
    """

# ---------------------------------------------------------
# 3. RISK AGENTS (TABLE FIX)
# ---------------------------------------------------------
def logic_audit_equity(department: str):
    df, _ = load_datasets()
    dept_df = df[df['Department'] == department].copy()
    peer_median = dept_df['Salary'].median()
    
    risks = dept_df[(dept_df['Performance_Rating'] >= 4) & (dept_df['Salary'] < peer_median)].copy()
    if risks.empty: return f"✅ No equity risks in {department}."

    cost = risks['Salary'].apply(lambda x: peer_median - x).sum()
    risks['Gap'] = peer_median - risks['Salary']
    risks['Proposed'] = peer_median
    
    # FIX: Added \n\n before table so it renders cleanly
    return f"""
### 🛡️ Equity Audit: {department}
**Risk:** {len(risks)} High Performers are underpaid vs Peers.
**Fix Cost:** ${cost:,.0f}

**Action Plan:**

{risks[['Name', 'Role', 'Salary', 'Proposed', 'Gap']].to_markdown(index=False)}
    """

def logic_check_succession():
    df, _ = load_datasets()
    leaders = df[df['Level'].isin(['Director', 'Principal'])]
    gaps = leaders[leaders['Successor_Status'] != 'Defined']
    
    if gaps.empty: return "✅ All leadership roles have defined successors."

    # FIX: Added \n\n before table
    return f"""
### 🕵️ Succession Gaps
**Found:** {len(gaps)} Critical Roles without successors.

**Action Required:**

{gaps[['Name', 'Role', 'Department']].to_markdown(index=False)}
    """

# ---------------------------------------------------------
# 4. TOOLS & AGENT FACTORY
# ---------------------------------------------------------
@tool(return_direct=True)
def run_expansion_model(query: str) -> str:
    """Solves expansion. Input: 'Hire 2 HRBP with 150000 budget'"""
    try:
        import re
        count = int(re.search(r'(\d+)', query).group(1))
        budget = int(re.search(r'(\d+)00', query).group(0))
        role = "HRBP" 
        if "Engineer" in query: role = "Software Engineer"
        if "Sales" in query: role = "Account Executive"
        return logic_solve_expansion(role, count, budget)
    except: return "Error parsing expansion request."

@tool(return_direct=True) 
def optimize_merit_budget(query: str) -> str:
    """Distributes merit. Input: 'Distribute 50000 for Sales'."""
    try:
        parts = query.split()
        budget = int([s for s in parts if s.isdigit()][0])
        dept = next((d for d in ['Engineering', 'Sales', 'Product', 'HR', 'Finance'] if d in query), None)
        return logic_optimize_merit(budget, dept)
    except: return "Error parsing merit request."

@tool(return_direct=True)
def run_equity_audit(query: str) -> str:
    """Audits equity. Input: 'Audit equity for Sales'"""
    dept = next((d for d in ['Engineering', 'Sales', 'HR', 'Finance'] if d in query), 'Sales')
    return logic_audit_equity(dept)

@tool(return_direct=True)
def find_succession_gaps(query: str) -> str:
    """Finds succession gaps. Input: 'Check succession risks'"""
    return logic_check_succession()

def get_consultant_agent():
    key = get_random_api_key()
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=key)
    
    df, _ = load_datasets()
    
    # Handle parsing errors to prevent crashes
    analyst = create_pandas_dataframe_agent(
        llm, 
        df, 
        verbose=True, 
        allow_dangerous_code=True, 
        handle_parsing_errors=True
    )
    
    tools = [
        Tool(name="Data_Analyst", func=analyst.invoke, description="General data queries"),
        run_expansion_model, 
        optimize_merit_budget,
        run_equity_audit, 
        find_succession_gaps
    ]
    
    return initialize_agent(
        tools, 
        llm, 
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, 
        verbose=True, 
        handle_parsing_errors=True
    )