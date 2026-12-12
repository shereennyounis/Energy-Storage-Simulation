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
├── HoursSimulation.py      # Single-hour energy flow & battery dispatch logic
├── Inventory.py            # Periodic review policy (N, M) & grid order fulfillment
├── Simulation.py           # Main simulation orchestrator, cost summary, & validation
├── UI.py                   # Results dashboard, charts, cost table, & CSV export
├── Ui_Style.py             # Custom CSS styling, header, & input forms
└── Ui_details.py           # Process tables & step-by-step daily calculation inspector


⚙️ Key FeaturesHourly Energy Dispatch:
Prioritizes direct solar supply to meet demand, stores surplus solar energy in the battery (accounting for charging efficiency), discharges the battery down to its minimum reserve, and relies on grid backup for any remaining deficit.
Stochastic Demand & Lead Time: Simulates daily demand variations across 5 demand levels and stochastic grid order delivery lead times (1–3 days).
Periodic Review Inventory Control: Evaluates energy position every $N$ days and places grid replenishment orders to restore energy up to target level $M$.
Comprehensive Cost Analysis: Tracks ordering, delivery, grid energy, battery holding, and solar waste costs.
Interactive Dashboard & Export: Includes real-time charts, a day-by-day calculation inspector, automated model validation checks, and CSV export.

🚀 Getting Started
Clone the Repository:
git clone [https://github.com/shereennyounis/Energy-Storage-Simulation.git](https://github.com/shereennyounis/Energy-Storage-Simulation.git) cd Energy-Storage-Simulation

Install Dependencies:
pip install streamlit pandas

Run the Application:
python -m streamlit run app.py
