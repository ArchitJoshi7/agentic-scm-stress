# Original Streamlit UI (preserved for reference)
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import sys

# Ensure src can be imported
sys.path.append(os.path.dirname(__file__))

from src.simulation import ManufacturingSimulation
from src.llm_analyzer import LLMAnalyzer

# Configuration
st.set_page_config(page_title="Manufacturing Stress Test", layout="wide")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

st.title("🏭 Manufacturing Stress Testing Platform")
st.markdown("Simulate operational disruptions and generate AI-powered risk analysis.")

# Sidebar - API Key and Scenario Inputs
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("NVIDIA API Key", type="password", help="Get this from build.nvidia.com")
    
    st.header("📉 Stress Scenario")
    machine_downtime = st.slider("Machine Downtime (Days)", 0, 15, 0)
    supplier_delay = st.slider("Supplier Delay (Days)", 0, 20, 0)
    demand_spike = st.slider("Demand Spike (%)", 0, 100, 0)
    
    run_sim = st.button("Run Simulation", type="primary")

# Main Content
if not os.path.exists(os.path.join(DATA_DIR, "machines.csv")):
    st.warning("Data files not found. Please run `python scripts/generate_synthetic_data.py` first.")
else:
    if run_sim:
        with st.spinner("Running simulation..."):
            sim = ManufacturingSimulation(DATA_DIR)
            results = sim.run(
                machine_downtime_days=machine_downtime,
                supplier_delay_days=supplier_delay,
                demand_spike_pct=demand_spike
            )
            
            # Layout
            col1, col2, col3, col4 = st.columns(4)
            
            summary = results["summary"]
            col1.metric("Total Demand", summary["total_demand"])
            col2.metric("Total Produced", summary["total_produced"])
            col3.metric("Delayed Orders", summary["total_delayed_orders"], delta=summary["total_delayed_orders"], delta_color="inverse")
            col4.metric("Stockout Days", summary["stockout_days"], delta=summary["stockout_days"], delta_color="inverse")
            
            st.divider()
            
            # Charts
            st.subheader("📊 Operational Metrics")
            logs_df = results["daily_logs"]
            
            fig_prod = px.line(logs_df, x="day", y=["demand", "produced"], title="Daily Demand vs Production")
            st.plotly_chart(fig_prod, use_container_width=True)
            
            fig_inv = px.line(logs_df, x="day", y=["raw_metal_stock", "finished_goods_stock"], title="Inventory Levels")
            st.plotly_chart(fig_inv, use_container_width=True)
            
            st.divider()
            
            # AI Analysis
            st.subheader("🤖 AI Risk Analysis")
            if not api_key:
                st.info("Provide an NVIDIA API key in the sidebar to generate AI analysis.")
            else:
                with st.spinner("Generating AI analysis..."):
                    analyzer = LLMAnalyzer(api_key=api_key)
                    scenario_inputs = {
                        "machine_downtime_days": machine_downtime,
                        "supplier_delay_days": supplier_delay,
                        "demand_spike_pct": demand_spike
                    }
                    analysis = analyzer.generate_analysis(scenario_inputs, results)
                    st.write(analysis)
    else:
        st.info("Adjust the stress parameters in the sidebar and click 'Run Simulation' to start.")
