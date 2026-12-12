# 🔋 Energy Storage Simulation

An interactive web-based simulation modeling a **Renewable Energy Storage System (Solar PV + Battery + Grid Backup)** using a **Periodic Review Inventory Model $(N, M)$**, built with Python and Streamlit.

---

## 📋 Overview

This project simulates hourly solar generation, fluctuating energy demand, battery charging/discharging dynamics, and periodic grid replenishment orders over multiple review cycles. It evaluates system reliability, state of charge (SOC), and total operational costs while validating physical and mathematical constraints.

---

## 🏗️ Project Architecture

The codebase is organized into modular components separating configuration, physical/stochastic modeling, simulation logic, and user interface:

```text
Energy-Storage-Simulation/
├── app.py                  # Main Streamlit entry point
├── config.py               # EnergyConfig dataclass & input validation
├── energyModels.py         # Solar generation, demand profile, & random generators
├── hourly_step.py          # Single-hour energy flow & battery dispatch logic
├── inventory_review.py     # Periodic review policy (N, M) & grid order fulfillment
├── Simulation.py           # Main simulation orchestrator, cost summary, & validation
├── UI.py                   # Results dashboard, charts, cost table, & CSV export
├── ui_styles.py            # Custom CSS styling, header, & input forms
├── ui_details.py           # Process tables & step-by-step daily calculation inspector
└── requirements.txt        # Project dependencies
