import pandas as pd
import streamlit as st

from config import EnergyConfig
from Ui_Style import apply_custom_css, render_header, render_inputs
from Ui_details import render_process_tables, render_day_inspection


def render_results(results: pd.DataFrame, summary: dict, validation: dict, config: EnergyConfig):
    render_process_tables(results)
    render_day_inspection(results, config)

    st.markdown('<div class="section">Charts</div>', unsafe_allow_html=True)
    chart_left, chart_right = st.columns(2)

    with chart_left:
        st.write("**Ending battery energy (kWh)**")
        st.line_chart(results.set_index("Day")[["Ending Battery Energy (kWh)"]])

    with chart_right:
        st.write("**Solar generation vs. energy demand (kWh)**")
        st.line_chart(results.set_index("Day")[["Solar Generation (kWh)", "Energy Demand (kWh)"]])

    st.markdown('<div class="section">6. Final Simulation Results</div>', unsafe_allow_html=True)
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Final Battery Energy", f"{summary['Final Battery Energy (kWh)']:.2f} kWh")
    r2.metric("Final SOC", f"{summary['Final SOC (%)']:.2f}%")
    r3.metric("Total Grid Backup", f"{summary['Total Grid Backup (kWh)']:.2f} kWh")
    r4.metric("Number of Grid Orders", summary["Number of Grid Orders"])

    r5, r6, r7 = st.columns(3)
    r5.metric("Total Solar Generation", f"{summary['Total Solar Generation (kWh)']:.2f} kWh")
    r6.metric("Total Energy Demand", f"{summary['Total Energy Demand (kWh)']:.2f} kWh")
    r7.metric("Total Grid Energy Ordered", f"{summary['Total Grid Energy Ordered (kWh)']:.2f} kWh")

    st.markdown('<div class="section">7. Cost Analysis</div>', unsafe_allow_html=True)
    cost_table = pd.DataFrame({
        "Cost Component": [
            "Ordering Cost",
            "Delivery Cost",
            "Grid Energy Cost",
            "Holding Cost",
            "Solar Waste Cost",
            "Total Cost",
        ],
        "Amount": [
            summary["Ordering Cost"],
            summary["Delivery Cost"],
            summary["Grid Energy Cost"],
            summary["Holding Cost"],
            summary["Solar Waste Cost"],
            summary["Total Cost"],
        ],
    })
    st.dataframe(cost_table.style.format({"Amount": "{:.2f}"}), width="stretch", hide_index=True)

    st.markdown('<div class="section">8. Model Validation</div>', unsafe_allow_html=True)
    for check, passed in validation.items():
        if passed:
            st.success(f"PASS — {check}")
        else:
            st.error(f"FAIL — {check}")

    st.markdown('<div class="section">9. Export Simulation Results</div>', unsafe_allow_html=True)
    csv_data = results.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Simulation Results (CSV)",
        data=csv_data,
        file_name="energy_storage_results.csv",
        mime="text/csv",
    )