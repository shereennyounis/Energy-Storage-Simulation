import streamlit as st
from config import EnergyConfig

def apply_custom_css():
    st.markdown("""
    <style>
    .main {
        background-color: #f5f7fa;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }
    h1 {
        text-align: center;
        color: #17365D;
    }
    .subtitle {
        text-align: center;
        color: #64748b;
        font-size: 17px;
        margin-bottom: 30px;
    }
    .section {
        background-color: #17365D;
        padding: 12px 18px;
        border-radius: 8px;
        color: white;
        font-size: 20px;
        font-weight: bold;
        margin-top: 25px;
        margin-bottom: 15px;
    }
    .stButton > button {
        background-color: #17365D;
        color: white;
        border-radius: 8px;
        height: 48px;
        font-size: 18px;
        font-weight: bold;
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #28578a;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)


def render_header():
    st.title("🔋 Energy Storage Simulation")
    st.markdown("""
    <div class="subtitle">
    Periodic Review Inventory Model Applied to Energy Storage Systems
    </div>
    """, unsafe_allow_html=True)

def render_inputs() -> EnergyConfig:
    st.markdown('<div class="section">1. Simulation Inputs</div>', unsafe_allow_html=True)
    st.write("Enter the system parameters before running the simulation.")

    col1, col2, col3 = st.columns(3)

    with col1:
        battery_capacity = st.number_input("Battery Capacity (kWh)", min_value=1.0, value=20.0, step=1.0)
        initial_energy = st.number_input("Initial Battery Energy (kWh)", min_value=0.0, value=10.0, step=1.0)
        minimum_energy = st.number_input("Minimum Battery Energy (kWh)", min_value=0.0, value=2.0, step=1.0)
        solar_peak_power = st.number_input("Solar Peak Power (kW)", min_value=0.0, value=8.0, step=1.0)

    with col2:
        weather = st.selectbox("Weather Condition", ["Sunny", "Partly Cloudy", "Cloudy"])
        base_demand = st.number_input("Base Energy Demand (kWh)", min_value=0.0, value=1.5, step=0.5)
        charging_efficiency = st.number_input("Charging Efficiency", min_value=0.01, max_value=1.0, value=0.95, step=0.01)
        discharging_efficiency = st.number_input("Discharging Efficiency", min_value=0.01, max_value=1.0, value=0.90, step=0.01)

    with col3:
        target_level_M = st.number_input("Target Level M (kWh)", min_value=0.0, value=16.0, step=1.0)
        review_period_N = st.number_input("Review Period N (Days)", min_value=1, value=5, step=1)
        simulation_cycles = st.number_input("Number of Simulation Cycles", min_value=1, value=5, step=1)
        random_seed = st.number_input("Random Seed", min_value=0, value=42, step=1)

    st.markdown('<div class="section">2. Cost Parameters</div>', unsafe_allow_html=True)
    cost1, cost2, cost3 = st.columns(3)

    with cost1:
        grid_ordering_cost = st.number_input("Grid Ordering Cost", min_value=0.0, value=20.0, step=1.0)
    with cost2:
        grid_delivery_cost = st.number_input("Grid Delivery Cost", min_value=0.0, value=10.0, step=1.0)
    with cost3:
        grid_energy_price = st.number_input("Grid Energy Price per kWh", min_value=0.0, value=1.0, step=0.1)

    cost4, cost5 = st.columns(2)

    with cost4:
        holding_cost_per_kwh_day = st.number_input("Holding Cost per kWh per Day", min_value=0.0, value=0.05, step=0.01)
    with cost5:
        solar_waste_cost_per_kwh = st.number_input("Solar Waste Cost per kWh", min_value=0.0, value=0.02, step=0.01)

    return EnergyConfig(
        battery_capacity=battery_capacity,
        initial_energy=initial_energy,
        minimum_energy=minimum_energy,
        solar_peak_power=solar_peak_power,
        weather=weather,
        base_demand=base_demand,
        target_level_M=target_level_M,
        review_period_N=int(review_period_N),
        simulation_cycles=int(simulation_cycles),
        charging_efficiency=charging_efficiency,
        discharging_efficiency=discharging_efficiency,
        grid_ordering_cost=grid_ordering_cost,
        grid_delivery_cost=grid_delivery_cost,
        grid_energy_price=grid_energy_price,
        holding_cost_per_kwh_day=holding_cost_per_kwh_day,
        solar_waste_cost_per_kwh=solar_waste_cost_per_kwh,
        random_seed=int(random_seed),
    )