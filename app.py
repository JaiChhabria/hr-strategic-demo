import streamlit as st
import pandas as pd
import graphviz
from backend_logic import get_consultant_agent

st.set_page_config(page_title="HR Consultant Suite", page_icon="👔", layout="wide")

st.markdown("""
<style>
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 50px; background-color: #f0f2f6; border-radius: 4px 4px 0px 0px; }
    .stTabs [aria-selected="true"] { background-color: #ffffff; border-bottom: 2px solid #4CAF50; }
    div.stButton > button { width: 100%; border-radius: 8px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

if 'active_agent' not in st.session_state: st.session_state.active_agent = "Router"

# --- SIDEBAR ---
with st.sidebar:
    st.title("👔 HR Consultant Suite")
    st.markdown("---")
    
    # Workflow Diagram
    act_col, def_col = "#4CAF50", "#ffffff"
    def get_style(node): return f'fillcolor="{act_col}", style="filled", fontcolor="white"' if node == st.session_state.active_agent else f'fillcolor="{def_col}", style="filled"'
    
    dot = f"""
    digraph G {{
        rankdir=TB; node [fontname="Arial", shape=box, style=rounded]; edge [color="#cccccc"];
        User [shape=oval, style=filled, fillcolor="#e6f3ff"];
        Router [label="🤖 Router", {get_style('Router')}];
        subgraph cluster_agents {{
            label = "Specialist Agents"; style=dashed; color=lightgrey;
            Risk [label="Risk & Retention", {get_style('Risk')}];
            Merit [label="Merit Optimizer", {get_style('Merit')}];
            Strategy [label="Strategy & Cost", {get_style('Strategy')}];
            Analyst [label="Data Analyst", {get_style('Analyst')}];
        }}
        User -> Router; Router -> Risk; Router -> Merit; Router -> Strategy; Router -> Analyst;
    }}
    """
    st.graphviz_chart(dot)
    st.info(f"**Status:** {st.session_state.active_agent}")
    if st.button("🔄 Reset"): st.session_state.active_agent = "Router"; st.rerun()

# --- MAIN TABS ---
st.title("Strategic HR Ecosystem")
tab1, tab2, tab3, tab4 = st.tabs(["🛡️ Risk & Retention", "💰 Comp & Merit", "🔮 Strategy & Modeling", "📊 Data Intel"])

# TAB 1: RISK & RETENTION
with tab1:
    st.header("Active Defense System")
    col1, col2 = st.columns([1, 2])
    with col1:
        task = st.radio("Select Mission:", ["Audit Pay Equity", "Find Succession Gaps"])
        if task == "Audit Pay Equity":
            dept = st.selectbox("Department", ["Sales", "Engineering", "HR", "Finance"])
            if st.button("Run Audit"):
                st.session_state.active_agent = "Risk"
                with st.spinner(f"🔍 Scanning {dept} for pay anomalies..."):
                    res = get_consultant_agent().invoke(f"Audit equity for {dept}")
                    st.session_state.res_1 = res['output']
                    st.rerun()
        elif task == "Find Succession Gaps":
            if st.button("Scan Leadership Bench"):
                st.session_state.active_agent = "Risk"
                with st.spinner("Identifying Single Points of Failure..."):
                    res = get_consultant_agent().invoke("Check succession risks")
                    st.session_state.res_1 = res['output']
                    st.rerun()
    with col2:
        if 'res_1' in st.session_state: st.markdown(st.session_state.res_1)

# TAB 2: MERIT OPTIMIZER (RESTORED)
with tab2:
    st.header("Merit Cycle Optimizer")
    col1, col2 = st.columns([1, 2])
    with col1:
        m_dept = st.selectbox("Target Dept", ["Engineering", "Sales", "HR", "Finance"])
        budget = st.number_input("Merit Budget ($)", value=50000, step=1000)
        if st.button("Run Optimization"):
            st.session_state.active_agent = "Merit"
            with st.spinner("Optimizing Allocation..."):
                res = get_consultant_agent().invoke(f"Distribute {budget} for {m_dept}")
                st.session_state.res_2 = res['output']
                st.rerun()
    with col2:
        if 'res_2' in st.session_state: st.markdown(st.session_state.res_2)

# TAB 3: STRATEGY (EXPANSION)
with tab3:
    st.header("Expansion Scenario Modeler")
    col1, col2 = st.columns([1, 2])
    with col1:
        role = st.selectbox("Role to Hire", ["HRBP", "Software Engineer", "Account Executive"])
        count = st.number_input("Headcount", value=2, min_value=1)
        budget_cap = st.number_input("Max Budget ($)", value=150000, step=10000)
        
        if st.button("Run Scenario"):
            st.session_state.active_agent = "Strategy"
            with st.spinner(f"Modeling costs for {role} in NA vs APAC..."):
                res = get_consultant_agent().invoke(f"Hire {count} {role} with {budget_cap} budget")
                st.session_state.res_3 = res['output']
                st.rerun()
    with col2:
        if 'res_3' in st.session_state: st.markdown(st.session_state.res_3)

# TAB 4: ANALYST
with tab4:
    st.header("Strategic Data Analyst")
    q = st.text_input("Query:", placeholder="e.g. List top 5 performers in Sales")
    if st.button("Ask Analyst"):
        st.session_state.active_agent = "Analyst"
        with st.spinner("Thinking..."):
            res = get_consultant_agent().invoke(f"Use Data_Analyst tool: {q}")
            st.session_state.res_4 = res['output']
            st.rerun()
    if 'res_4' in st.session_state: st.markdown(st.session_state.res_4)