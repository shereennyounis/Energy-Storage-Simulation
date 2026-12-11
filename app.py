"""
Energy Storage Simulation
Periodic Review Inventory Model Applied to Energy Storage Systems

Run locally:   streamlit run app.py
Deploy:        Streamlit Community Cloud (main file path: app.py)
"""

import math
import random
from dataclasses import dataclass

import pandas as pd
import streamlit as st


# =====================================================
# 1. SIMULATION CONFIGURATION
# =====================================================

@dataclass
class EnergyConfig:

    battery_capacity: float = 20.0
    initial_energy: float = 10.0
    minimum_energy: float = 2.0

    solar_peak_power: float = 8.0
    weather: str = "Sunny"

    base_demand: float = 1.5

    target_level_M: float = 16.0
    review_period_N: int = 5
    simulation_cycles: int = 5

    charging_efficiency: float = 0.95
    discharging_efficiency: float = 0.90

    grid_ordering_cost: float = 20.0
    grid_delivery_cost: float = 10.0
    grid_energy_price: float = 1.0

    holding_cost_per_kwh_day: float = 0.05
    solar_waste_cost_per_kwh: float = 0.02

    random_seed: int = 42


# =====================================================
# 2. VALIDATION
# =====================================================

def validate_config(config):

    errors = []

    if config.battery_capacity <= 0:
        errors.append("Battery capacity must be positive.")

    if not 0 <= config.initial_energy <= config.battery_capacity:
        errors.append("Initial energy must be within battery capacity.")

    if not 0 <= config.minimum_energy <= config.battery_capacity:
        errors.append("Minimum energy must be within battery capacity.")

    if config.initial_energy < config.minimum_energy:
        errors.append("Initial energy cannot be below minimum energy.")

    if config.solar_peak_power < 0:
        errors.append("Solar peak power cannot be negative.")

    if config.base_demand < 0:
        errors.append("Base demand cannot be negative.")

    if config.target_level_M < 0:
        errors.append("Target level M cannot be negative.")

    if config.target_level_M > config.battery_capacity:
        errors.append("Target level M cannot exceed battery capacity.")

    if config.review_period_N <= 0:
        errors.append("Review period N must be positive.")

    if config.simulation_cycles <= 0:
        errors.append("Simulation cycles must be positive.")

    if not 0 < config.charging_efficiency <= 1:
        errors.append("Charging efficiency must be between 0 and 1.")

    if not 0 < config.discharging_efficiency <= 1:
        errors.append("Discharging efficiency must be between 0 and 1.")

    if config.weather not in ["Sunny", "Partly Cloudy", "Cloudy"]:
        errors.append("Invalid weather option.")

    return errors


# =====================================================
# 3. RANDOM DEMAND LEVEL
# =====================================================

def generate_demand_level(rng):

    digit = rng.randint(1, 100)

    if digit <= 10:
        level = 0
    elif digit <= 35:
        level = 1
    elif digit <= 70:
        level = 2
    elif digit <= 91:
        level = 3
    else:
        level = 4

    return digit, level


# =====================================================
# 4. RANDOM LEAD TIME
# =====================================================

def generate_lead_time(rng):

    digit = rng.randint(1, 10)

    if digit <= 6:
        lead_time = 1
    elif digit <= 9:
        lead_time = 2
    else:
        lead_time = 3

    return digit, lead_time


# =====================================================
# 5. SOLAR GENERATION
# =====================================================

def calculate_solar_power(hour, config):

    weather_factors = {
        "Sunny": 1.0,
        "Partly Cloudy": 0.65,
        "Cloudy": 0.30
    }

    weather_factor = weather_factors[config.weather]

    if hour < 6 or hour > 18:
        return 0.0

    solar_factor = math.sin(
        math.pi * (hour - 6) / 12
    )

    solar_power = (
        config.solar_peak_power
        * solar_factor
        * weather_factor
    )

    return max(0.0, solar_power)


# =====================================================
# 6. HOURLY DEMAND
# =====================================================

def calculate_demand(hour, config, demand_multiplier):

    demand = config.base_demand

    if 6 <= hour <= 9:
        demand += 1.0

    elif 17 <= hour <= 22:
        demand += 2.0

    return demand * demand_multiplier


# =====================================================
# 7. MAIN SIMULATION
# =====================================================

def run_simulation(config):

    errors = validate_config(config)

    if errors:
        raise ValueError("\n".join(errors))

    rng = random.Random(config.random_seed)

    total_days = (
        config.review_period_N
        * config.simulation_cycles
    )

    battery_energy = config.initial_energy

    pending_orders = []

    daily_records = []

    total_ordering_cost = 0.0
    total_delivery_cost = 0.0
    total_grid_energy_cost = 0.0
    total_holding_cost = 0.0
    total_solar_waste_cost = 0.0

    total_solar_generation = 0.0
    total_energy_demand = 0.0
    total_grid_backup = 0.0
    total_grid_energy_ordered = 0.0

    number_of_orders = 0

    # Demand multipliers for the five demand levels.
    demand_multipliers = {
        0: 0.8,
        1: 0.9,
        2: 1.0,
        3: 1.1,
        4: 1.2
    }

    # =================================================
    # DAY LOOP
    # =================================================

    for day in range(1, total_days + 1):

        beginning_energy = battery_energy

        daily_solar = 0.0
        daily_demand = 0.0
        daily_grid_backup = 0.0

        daily_grid_received = 0.0
        daily_grid_stored = 0.0
        daily_grid_waste = 0.0

        daily_solar_direct = 0.0
        daily_solar_stored_input = 0.0
        daily_solar_waste = 0.0

        daily_battery_delivered = 0.0
        daily_battery_withdrawal = 0.0

        charged_during_day = False
        discharged_during_day = False

        # ---------------------------------------------
        # 1. RECEIVE DUE GRID ORDERS
        # ---------------------------------------------

        remaining_orders = []

        for order in pending_orders:

            if order["arrival_day"] <= day:

                received_quantity = order["quantity"]

                daily_grid_received += received_quantity

                total_grid_energy_cost += (
                    received_quantity
                    * config.grid_energy_price
                )

                available_space = max(
                    0.0,
                    config.battery_capacity - battery_energy
                )

                max_grid_input = (
                    available_space
                    / config.charging_efficiency
                )

                accepted_grid_input = min(
                    received_quantity,
                    max_grid_input
                )

                stored_grid_energy = (
                    accepted_grid_input
                    * config.charging_efficiency
                )

                battery_energy += stored_grid_energy

                daily_grid_stored += stored_grid_energy

                daily_grid_waste += (
                    received_quantity - accepted_grid_input
                )

                if stored_grid_energy > 0:
                    charged_during_day = True

            else:
                remaining_orders.append(order)

        pending_orders = remaining_orders

        # ---------------------------------------------
        # 2. GENERATE DAILY DEMAND LEVEL
        # ---------------------------------------------

        demand_digit, demand_level = generate_demand_level(rng)

        demand_multiplier = demand_multipliers[demand_level]

        # ---------------------------------------------
        # 3. HOURLY SIMULATION
        # ---------------------------------------------

        for hour in range(24):

            solar_energy = calculate_solar_power(hour, config)

            demand_energy = calculate_demand(
                hour,
                config,
                demand_multiplier
            )

            daily_solar += solar_energy
            daily_demand += demand_energy

            remaining_solar = solar_energy
            remaining_demand = demand_energy

            # Initialize hourly variables.
            # This prevents the UnboundLocalError.
            solar_direct = 0.0
            solar_charge_input = 0.0
            solar_stored_energy = 0.0
            solar_wasted = 0.0

            battery_delivered = 0.0
            withdrawal_energy = 0.0

            grid_backup = 0.0

            # -----------------------------------------
            # A. SOLAR SUPPLIES DEMAND FIRST
            # -----------------------------------------

            solar_direct = min(
                remaining_solar,
                remaining_demand
            )

            remaining_solar -= solar_direct
            remaining_demand -= solar_direct

            daily_solar_direct += solar_direct

            # -----------------------------------------
            # B. SURPLUS SOLAR CHARGES THE BATTERY
            # -----------------------------------------

            available_space = max(
                0.0,
                config.battery_capacity - battery_energy
            )

            max_charge_input = (
                available_space
                / config.charging_efficiency
            )

            solar_charge_input = min(
                remaining_solar,
                max_charge_input
            )

            solar_stored_energy = (
                solar_charge_input
                * config.charging_efficiency
            )

            battery_energy += solar_stored_energy

            remaining_solar -= solar_charge_input

            solar_wasted = max(0.0, remaining_solar)

            daily_solar_stored_input += solar_charge_input
            daily_solar_waste += solar_wasted

            if solar_stored_energy > 0:
                charged_during_day = True

            # -----------------------------------------
            # C. BATTERY SUPPLIES REMAINING DEMAND
            # -----------------------------------------

            available_battery_energy = max(
                0.0,
                battery_energy - config.minimum_energy
            )

            max_deliverable_energy = (
                available_battery_energy
                * config.discharging_efficiency
            )

            battery_delivered = min(
                remaining_demand,
                max_deliverable_energy
            )

            withdrawal_energy = (
                battery_delivered
                / config.discharging_efficiency
            )

            battery_energy -= withdrawal_energy

            remaining_demand -= battery_delivered

            daily_battery_delivered += battery_delivered
            daily_battery_withdrawal += withdrawal_energy

            if withdrawal_energy > 0:
                discharged_during_day = True

            # -----------------------------------------
            # D. GRID BACKUP SUPPLIES ANY DEFICIT
            # -----------------------------------------

            grid_backup = max(0.0, remaining_demand)

            daily_grid_backup += grid_backup

            # -----------------------------------------
            # E. BATTERY SAFETY CHECK
            # -----------------------------------------

            battery_energy = max(
                config.minimum_energy,
                min(config.battery_capacity, battery_energy)
            )

        # =================================================
        # END OF DAY
        # =================================================

        total_solar_generation += daily_solar
        total_energy_demand += daily_demand
        total_grid_backup += daily_grid_backup

        total_holding_cost += (
            battery_energy
            * config.holding_cost_per_kwh_day
        )

        total_solar_waste_cost += (
            daily_solar_waste
            * config.solar_waste_cost_per_kwh
        )

        # ---------------------------------------------
        # 4. PERIODIC REVIEW SYSTEM
        # ---------------------------------------------

        review_day = (day % config.review_period_N == 0)

        order_quantity = 0.0
        lead_time_digit = None
        lead_time = None
        expected_arrival_day = None

        outstanding_before_order = sum(
            order["quantity"]
            for order in pending_orders
        )

        energy_position = (
            battery_energy + outstanding_before_order
        )

        if review_day:

            order_quantity = max(
                0.0,
                config.target_level_M - energy_position
            )

            if order_quantity > 0:

                lead_time_digit, lead_time = generate_lead_time(rng)

                expected_arrival_day = day + lead_time

                pending_orders.append({
                    "quantity": order_quantity,
                    "arrival_day": expected_arrival_day
                })

                number_of_orders += 1

                total_grid_energy_ordered += order_quantity

                total_ordering_cost += config.grid_ordering_cost

                total_delivery_cost += config.grid_delivery_cost

                # Update energy position after placing the order.
                energy_position += order_quantity

        outstanding_orders = sum(
            order["quantity"]
            for order in pending_orders
        )

        # ---------------------------------------------
        # 5. BATTERY STATUS
        # ---------------------------------------------

        if charged_during_day and not discharged_during_day:
            battery_status = "CHARGING"

        elif discharged_during_day and not charged_during_day:
            battery_status = "DISCHARGING"

        elif charged_during_day and discharged_during_day:
            battery_status = "CHARGING & DISCHARGING"

        else:
            battery_status = "IDLE"

        # ---------------------------------------------
        # 6. SAVE DAILY RESULTS
        # ---------------------------------------------

        cycle = math.ceil(
            day / config.review_period_N
        )

        soc = (
            battery_energy
            / config.battery_capacity
        ) * 100

        daily_records.append({

            "Day": day,
            "Cycle": cycle,

            "Demand Random Digit": demand_digit,
            "Demand Level": demand_level,

            "Solar Generation (kWh)": daily_solar,
            "Energy Demand (kWh)": daily_demand,

            "Solar Direct Supply (kWh)": daily_solar_direct,
            "Solar Stored Input (kWh)": daily_solar_stored_input,
            "Solar Waste (kWh)": daily_solar_waste,

            "Battery Beginning Energy (kWh)": beginning_energy,
            "Battery Withdrawal (kWh)": daily_battery_withdrawal,
            "Battery Delivered Energy (kWh)": daily_battery_delivered,

            "Grid Backup (kWh)": daily_grid_backup,

            "Grid Order Received (kWh)": daily_grid_received,
            "Grid Stored Energy (kWh)": daily_grid_stored,
            "Grid Waste (kWh)": daily_grid_waste,

            "Ending Battery Energy (kWh)": battery_energy,

            "Review Day": review_day,

            "Energy Position (kWh)": energy_position,

            "Order Quantity (kWh)": order_quantity,

            "Lead Time Random Digit": lead_time_digit,
            "Lead Time (Days)": lead_time,
            "Expected Arrival Day": expected_arrival_day,

            "Outstanding Grid Orders (kWh)": outstanding_orders,

            "SOC (%)": soc,

            "Battery Status": battery_status
        })

    # =====================================================
    # 7. RESULTS DATAFRAME
    # =====================================================

    results = pd.DataFrame(daily_records)

    # =====================================================
    # 8. COST SUMMARY
    # =====================================================

    total_cost = (
        total_ordering_cost
        + total_delivery_cost
        + total_grid_energy_cost
        + total_holding_cost
        + total_solar_waste_cost
    )

    summary = {

        "Final Battery Energy (kWh)": battery_energy,

        "Final SOC (%)": (
            battery_energy / config.battery_capacity
        ) * 100,

        "Total Solar Generation (kWh)": total_solar_generation,

        "Total Energy Demand (kWh)": total_energy_demand,

        "Total Grid Backup (kWh)": total_grid_backup,

        "Total Grid Energy Ordered (kWh)": total_grid_energy_ordered,

        "Number of Grid Orders": number_of_orders,

        "Ordering Cost": total_ordering_cost,

        "Delivery Cost": total_delivery_cost,

        "Grid Energy Cost": total_grid_energy_cost,

        "Holding Cost": total_holding_cost,

        "Solar Waste Cost": total_solar_waste_cost,

        "Total Cost": total_cost
    }

    # =====================================================
    # 9. VALIDATION CHECKS
    # =====================================================

    validation = {

        "Battery never exceeds maximum capacity":
            results["Ending Battery Energy (kWh)"].max()
            <= config.battery_capacity + 1e-6,

        "Battery never goes below minimum energy":
            results["Ending Battery Energy (kWh)"].min()
            >= config.minimum_energy - 1e-6,

        "Battery energy remains non-negative":
            results["Ending Battery Energy (kWh)"].min() >= 0,

        "Solar generation is non-negative":
            results["Solar Generation (kWh)"].min() >= 0,

        "Energy demand is non-negative":
            results["Energy Demand (kWh)"].min() >= 0,

        "Grid backup is non-negative":
            results["Grid Backup (kWh)"].min() >= 0,

        "Simulation contains all expected days":
            len(results) == total_days
    }

    return results, summary, validation


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Energy Storage Simulation",
    page_icon="🔋",
    layout="wide"
)


# =====================================================
# CUSTOM DESIGN
# =====================================================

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


# =====================================================
# HEADER
# =====================================================

st.title("🔋 Energy Storage Simulation")

st.markdown("""
<div class="subtitle">
Periodic Review Inventory Model Applied to Energy Storage Systems
</div>
""", unsafe_allow_html=True)


# =====================================================
# 1. INPUT SECTION
# =====================================================

st.markdown(
    '<div class="section">1. Simulation Inputs</div>',
    unsafe_allow_html=True
)

st.write("Enter the system parameters before running the simulation.")

col1, col2, col3 = st.columns(3)

with col1:

    battery_capacity = st.number_input(
        "Battery Capacity (kWh)",
        min_value=1.0,
        value=20.0,
        step=1.0
    )

    initial_energy = st.number_input(
        "Initial Battery Energy (kWh)",
        min_value=0.0,
        value=10.0,
        step=1.0
    )

    minimum_energy = st.number_input(
        "Minimum Battery Energy (kWh)",
        min_value=0.0,
        value=2.0,
        step=1.0
    )

    solar_peak_power = st.number_input(
        "Solar Peak Power (kW)",
        min_value=0.0,
        value=8.0,
        step=1.0
    )

with col2:

    weather = st.selectbox(
        "Weather Condition",
        ["Sunny", "Partly Cloudy", "Cloudy"]
    )

    base_demand = st.number_input(
        "Base Energy Demand (kWh)",
        min_value=0.0,
        value=1.5,
        step=0.5
    )

    charging_efficiency = st.number_input(
        "Charging Efficiency",
        min_value=0.01,
        max_value=1.0,
        value=0.95,
        step=0.01
    )

    discharging_efficiency = st.number_input(
        "Discharging Efficiency",
        min_value=0.01,
        max_value=1.0,
        value=0.90,
        step=0.01
    )

with col3:

    target_level_M = st.number_input(
        "Target Level M (kWh)",
        min_value=0.0,
        value=16.0,
        step=1.0
    )

    review_period_N = st.number_input(
        "Review Period N (Days)",
        min_value=1,
        value=5,
        step=1
    )

    simulation_cycles = st.number_input(
        "Number of Simulation Cycles",
        min_value=1,
        value=5,
        step=1
    )

    random_seed = st.number_input(
        "Random Seed",
        min_value=0,
        value=42,
        step=1
    )


# =====================================================
# 2. COST PARAMETERS
# =====================================================

st.markdown(
    '<div class="section">2. Cost Parameters</div>',
    unsafe_allow_html=True
)

cost1, cost2, cost3 = st.columns(3)

with cost1:

    grid_ordering_cost = st.number_input(
        "Grid Ordering Cost",
        min_value=0.0,
        value=20.0,
        step=1.0
    )

with cost2:

    grid_delivery_cost = st.number_input(
        "Grid Delivery Cost",
        min_value=0.0,
        value=10.0,
        step=1.0
    )

with cost3:

    grid_energy_price = st.number_input(
        "Grid Energy Price per kWh",
        min_value=0.0,
        value=1.0,
        step=0.1
    )

cost4, cost5 = st.columns(2)

with cost4:

    holding_cost_per_kwh_day = st.number_input(
        "Holding Cost per kWh per Day",
        min_value=0.0,
        value=0.05,
        step=0.01
    )

with cost5:

    solar_waste_cost_per_kwh = st.number_input(
        "Solar Waste Cost per kWh",
        min_value=0.0,
        value=0.02,
        step=0.01
    )


# =====================================================
# 3. RUN SIMULATION
# =====================================================

st.markdown("---")

run_button = st.button(
    "▶ RUN ENERGY STORAGE SIMULATION",
    width="stretch"
)


if run_button:

    config = EnergyConfig(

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

        random_seed=int(random_seed)
    )

    errors = validate_config(config)

    if errors:

        st.error("Please correct the following input errors:")

        for error in errors:
            st.write("•", error)

    else:

        try:

            results, summary, validation = run_simulation(config)

            st.session_state["results"] = results
            st.session_state["summary"] = summary
            st.session_state["validation"] = validation
            st.session_state["config"] = config

            st.success("Simulation completed successfully!")

        except Exception as e:

            st.error(f"Simulation Error: {e}")


# =====================================================
# DISPLAY RESULTS IF AVAILABLE
# =====================================================

if "results" in st.session_state:

    results = st.session_state["results"]
    summary = st.session_state["summary"]
    validation = st.session_state["validation"]
    config = st.session_state["config"]


    # =================================================
    # 4. SIMULATION PROCESS
    # =================================================

    st.markdown(
        '<div class="section">3. Simulation Process</div>',
        unsafe_allow_html=True
    )

    st.write("""
    The system simulates solar generation, energy demand,
    battery charging and discharging, and grid backup.
    """)

    process_table = results[[
        "Day",
        "Battery Beginning Energy (kWh)",
        "Solar Generation (kWh)",
        "Energy Demand (kWh)",
        "Solar Direct Supply (kWh)",
        "Solar Stored Input (kWh)",
        "Battery Delivered Energy (kWh)",
        "Grid Backup (kWh)",
        "Ending Battery Energy (kWh)"
    ]].copy()

    st.dataframe(
        process_table.round(2),
        width="stretch",
        hide_index=True
    )


    # =================================================
    # 5. PERIODIC REVIEW PROCESS
    # =================================================

    st.markdown(
        '<div class="section">4. Periodic Review Process</div>',
        unsafe_allow_html=True
    )

    st.write("""
    At the end of every N days, the inventory position is reviewed.
    The system calculates the order quantity required to reach target level M.
    """)

    review_table = results[results["Review Day"] == True][[
        "Day",
        "Ending Battery Energy (kWh)",
        "Outstanding Grid Orders (kWh)",
        "Energy Position (kWh)",
        "Order Quantity (kWh)",
        "Lead Time Random Digit",
        "Lead Time (Days)",
        "Expected Arrival Day"
    ]].copy()

    st.dataframe(
        review_table.round(2),
        width="stretch",
        hide_index=True
    )


    # =================================================
    # 6. DAY-BY-DAY CALCULATION
    # =================================================

    st.markdown(
        '<div class="section">5. Detailed Calculation Process</div>',
        unsafe_allow_html=True
    )

    selected_day = st.selectbox(
        "Select a simulation day to inspect:",
        results["Day"].tolist()
    )

    row = results[results["Day"] == selected_day].iloc[0]

    st.subheader(f"Day {selected_day} Calculation")

    st.write("**Step 1 — Solar Generation**")

    st.write(
        f"Total solar energy generated = "
        f"{row['Solar Generation (kWh)']:.2f} kWh"
    )

    st.write("**Step 2 — Energy Demand**")

    st.write(
        f"Total energy demand = "
        f"{row['Energy Demand (kWh)']:.2f} kWh"
    )

    st.write("**Step 3 — Solar Supplies Demand First**")

    st.write(
        f"Solar direct supply = "
        f"{row['Solar Direct Supply (kWh)']:.2f} kWh"
    )

    st.write("**Step 4 — Surplus Solar Charges the Battery**")

    st.write(
        f"Solar input used for charging = "
        f"{row['Solar Stored Input (kWh)']:.2f} kWh"
    )

    st.write(
        f"Stored solar energy = Solar input × Charging Efficiency"
    )

    st.write("**Step 5 — Battery Supplies Remaining Demand**")

    st.write(
        f"Battery energy delivered = "
        f"{row['Battery Delivered Energy (kWh)']:.2f} kWh"
    )

    st.write("**Step 6 — Grid Backup**")

    st.write(
        f"Grid backup = "
        f"{row['Grid Backup (kWh)']:.2f} kWh"
    )

    st.write("**Step 7 — Ending Battery Energy**")

    st.write(
        f"Beginning energy = "
        f"{row['Battery Beginning Energy (kWh)']:.2f} kWh"
    )

    st.write(
        f"Ending energy = "
        f"{row['Ending Battery Energy (kWh)']:.2f} kWh"
    )

    if row["Review Day"]:

        if row["Order Quantity (kWh)"] > 0:
            lead_time_text = f"{int(row['Lead Time (Days)'])} days"
        else:
            lead_time_text = "n/a (no order placed)"

        st.info(
            f"""
            Periodic Review Day

            Energy Position = {row['Energy Position (kWh)']:.2f} kWh

            Target Level M = {config.target_level_M:.2f} kWh

            Order Quantity = {row['Order Quantity (kWh)']:.2f} kWh

            Lead Time = {lead_time_text}
            """
        )

    else:

        st.write(
            f"Next periodic review is scheduled according to "
            f"the review period N = {config.review_period_N} days."
        )


    # =================================================
    # 6b. CHARTS
    # =================================================

    st.markdown(
        '<div class="section">Charts</div>',
        unsafe_allow_html=True
    )

    chart_left, chart_right = st.columns(2)

    with chart_left:
        st.write("**Ending battery energy (kWh)**")
        st.line_chart(
            results.set_index("Day")[["Ending Battery Energy (kWh)"]]
        )

    with chart_right:
        st.write("**Solar generation vs. energy demand (kWh)**")
        st.line_chart(
            results.set_index("Day")[[
                "Solar Generation (kWh)",
                "Energy Demand (kWh)"
            ]]
        )


    # =================================================
    # 7. FINAL SIMULATION RESULTS
    # =================================================

    st.markdown(
        '<div class="section">6. Final Simulation Results</div>',
        unsafe_allow_html=True
    )

    r1, r2, r3, r4 = st.columns(4)

    r1.metric(
        "Final Battery Energy",
        f"{summary['Final Battery Energy (kWh)']:.2f} kWh"
    )

    r2.metric(
        "Final SOC",
        f"{summary['Final SOC (%)']:.2f}%"
    )

    r3.metric(
        "Total Grid Backup",
        f"{summary['Total Grid Backup (kWh)']:.2f} kWh"
    )

    r4.metric(
        "Number of Grid Orders",
        summary["Number of Grid Orders"]
    )

    r5, r6, r7 = st.columns(3)

    r5.metric(
        "Total Solar Generation",
        f"{summary['Total Solar Generation (kWh)']:.2f} kWh"
    )

    r6.metric(
        "Total Energy Demand",
        f"{summary['Total Energy Demand (kWh)']:.2f} kWh"
    )

    r7.metric(
        "Total Grid Energy Ordered",
        f"{summary['Total Grid Energy Ordered (kWh)']:.2f} kWh"
    )


    # =================================================
    # 8. COST ANALYSIS
    # =================================================

    st.markdown(
        '<div class="section">7. Cost Analysis</div>',
        unsafe_allow_html=True
    )

    cost_table = pd.DataFrame({

        "Cost Component": [
            "Ordering Cost",
            "Delivery Cost",
            "Grid Energy Cost",
            "Holding Cost",
            "Solar Waste Cost",
            "Total Cost"
        ],

        "Amount": [
            summary["Ordering Cost"],
            summary["Delivery Cost"],
            summary["Grid Energy Cost"],
            summary["Holding Cost"],
            summary["Solar Waste Cost"],
            summary["Total Cost"]
        ]

    })

    st.dataframe(
        cost_table.style.format({"Amount": "{:.2f}"}),
        width="stretch",
        hide_index=True
    )


    # =================================================
    # 9. VALIDATION
    # =================================================

    st.markdown(
        '<div class="section">8. Model Validation</div>',
        unsafe_allow_html=True
    )

    for check, passed in validation.items():

        if passed:
            st.success(f"PASS — {check}")
        else:
            st.error(f"FAIL — {check}")


    # =================================================
    # 10. DOWNLOAD RESULTS
    # =================================================

    st.markdown(
        '<div class="section">9. Export Simulation Results</div>',
        unsafe_allow_html=True
    )

    csv_data = results.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Simulation Results (CSV)",
        data=csv_data,
        file_name="energy_storage_results.csv",
        mime="text/csv"
    )

else:

    st.info(
        "Enter the simulation parameters above, "
        "then click RUN ENERGY STORAGE SIMULATION."
    )
