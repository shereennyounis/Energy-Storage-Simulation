import pandas as pd
import streamlit as st
from config import EnergyConfig

def render_process_tables(results: pd.DataFrame):
    st.markdown('<div class="section">3. Simulation Process</div>', unsafe_allow_html=True)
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
        "Ending Battery Energy (kWh)",
    ]].copy()
    st.dataframe(process_table.round(2), width="stretch", hide_index=True)

    st.markdown('<div class="section">4. Periodic Review Process</div>', unsafe_allow_html=True)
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
        "Expected Arrival Day",
    ]].copy()
    st.dataframe(review_table.round(2), width="stretch", hide_index=True)

def render_day_inspection(results: pd.DataFrame, config: EnergyConfig):
    st.markdown('<div class="section">5. Detailed Calculation Process</div>', unsafe_allow_html=True)
    selected_day = st.selectbox("Select a simulation day to inspect:", results["Day"].tolist())
    row = results[results["Day"] == selected_day].iloc[0]

    st.subheader(f"Day {selected_day} Calculation")
    st.write("**Step 1 — Solar Generation**")
    st.write(f"Total solar energy generated = {row['Solar Generation (kWh)']:.2f} kWh")

    st.write("**Step 2 — Energy Demand**")
    st.write(f"Total energy demand = {row['Energy Demand (kWh)']:.2f} kWh")

    st.write("**Step 3 — Solar Supplies Demand First**")
    st.write(f"Solar direct supply = {row['Solar Direct Supply (kWh)']:.2f} kWh")

    st.write("**Step 4 — Surplus Solar Charges the Battery**")
    st.write(f"Solar input used for charging = {row['Solar Stored Input (kWh)']:.2f} kWh")
    st.write("Stored solar energy = Solar input × Charging Efficiency")

    st.write("**Step 5 — Battery Supplies Remaining Demand**")
    st.write(f"Battery energy delivered = {row['Battery Delivered Energy (kWh)']:.2f} kWh")

    st.write("**Step 6 — Grid Backup**")
    st.write(f"Grid backup = {row['Grid Backup (kWh)']:.2f} kWh")

    st.write("**Step 7 — Ending Battery Energy**")
    st.write(f"Beginning energy = {row['Battery Beginning Energy (kWh)']:.2f} kWh")
    st.write(f"Ending energy = {row['Ending Battery Energy (kWh)']:.2f} kWh")

    if row["Review Day"]:
        lead_time_text = (
            f"{int(row['Lead Time (Days)'])} days"
            if row["Order Quantity (kWh)"] > 0
            else "n/a (no order placed)"
        )
        st.info(f"""
        Periodic Review Day

        Energy Position = {row['Energy Position (kWh)']:.2f} kWh

        Target Level M = {config.target_level_M:.2f} kWh

        Order Quantity = {row['Order Quantity (kWh)']:.2f} kWh

        Lead Time = {lead_time_text}
        """)
    else:
        st.write(
            f"Next periodic review is scheduled according to "
            f"the review period N = {config.review_period_N} days."
        )