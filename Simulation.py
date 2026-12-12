import math
import random
import pandas as pd

from config import EnergyConfig, validate_config
from energyModels import generate_demand_level
from HoursSimulation import simulate_hour
from Inventory import receive_due_orders, evaluate_periodic_review


def run_simulation(config: EnergyConfig):
    errors = validate_config(config)
    if errors:
        raise ValueError("\n".join(errors))

    rng = random.Random(config.random_seed)
    total_days = config.review_period_N * config.simulation_cycles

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

    demand_multipliers = {0: 0.8, 1: 0.9, 2: 1.0, 3: 1.1, 4: 1.2}

    for day in range(1, total_days + 1):
        beginning_energy = battery_energy
        charged_during_day = False
        discharged_during_day = False

        order_receipt = receive_due_orders(day, battery_energy, pending_orders, config)
        battery_energy = order_receipt["battery_energy"]
        pending_orders = order_receipt["pending_orders"]
        total_grid_energy_cost += order_receipt["grid_energy_cost"]
        if order_receipt["daily_grid_stored"] > 0:
            charged_during_day = True

        demand_digit, demand_level = generate_demand_level(rng)
        demand_multiplier = demand_multipliers[demand_level]

        daily_solar = daily_demand = daily_grid_backup = 0.0
        daily_solar_direct = daily_solar_stored_input = daily_solar_waste = 0.0
        daily_battery_delivered = daily_battery_withdrawal = 0.0

        for hour in range(24):
            step = simulate_hour(hour, battery_energy, demand_multiplier, config)
            battery_energy = step["battery_energy"]

            daily_solar += step["solar_energy"]
            daily_demand += step["demand_energy"]
            daily_solar_direct += step["solar_direct"]
            daily_solar_stored_input += step["solar_charge_input"]
            daily_solar_waste += step["solar_wasted"]
            daily_battery_delivered += step["battery_delivered"]
            daily_battery_withdrawal += step["withdrawal_energy"]
            daily_grid_backup += step["grid_backup"]

            if step["solar_stored_energy"] > 0:
                charged_during_day = True
            if step["withdrawal_energy"] > 0:
                discharged_during_day = True

        total_solar_generation += daily_solar
        total_energy_demand += daily_demand
        total_grid_backup += daily_grid_backup
        total_holding_cost += battery_energy * config.holding_cost_per_kwh_day
        total_solar_waste_cost += daily_solar_waste * config.solar_waste_cost_per_kwh

        review = evaluate_periodic_review(day, battery_energy, pending_orders, rng, config)
        if review["order_placed"]:
            number_of_orders += 1
            total_grid_energy_ordered += review["order_quantity"]
            total_ordering_cost += config.grid_ordering_cost
            total_delivery_cost += config.grid_delivery_cost

        if charged_during_day and not discharged_during_day:
            battery_status = "CHARGING"
        elif discharged_during_day and not charged_during_day:
            battery_status = "DISCHARGING"
        elif charged_during_day and discharged_during_day:
            battery_status = "CHARGING & DISCHARGING"
        else:
            battery_status = "IDLE"

        daily_records.append({
            "Day": day,
            "Cycle": math.ceil(day / config.review_period_N),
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
            "Grid Order Received (kWh)": order_receipt["daily_grid_received"],
            "Grid Stored Energy (kWh)": order_receipt["daily_grid_stored"],
            "Grid Waste (kWh)": order_receipt["daily_grid_waste"],
            "Ending Battery Energy (kWh)": battery_energy,
            "Review Day": review["review_day"],
            "Energy Position (kWh)": review["energy_position"],
            "Order Quantity (kWh)": review["order_quantity"],
            "Lead Time Random Digit": review["lead_time_digit"],
            "Lead Time (Days)": review["lead_time"],
            "Expected Arrival Day": review["expected_arrival_day"],
            "Outstanding Grid Orders (kWh)": review["outstanding_orders"],
            "SOC (%)": (battery_energy / config.battery_capacity) * 100,
            "Battery Status": battery_status,
        })

    results = pd.DataFrame(daily_records)

    summary = {
        "Final Battery Energy (kWh)": battery_energy,
        "Final SOC (%)": (battery_energy / config.battery_capacity) * 100,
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
        "Total Cost": (
            total_ordering_cost
            + total_delivery_cost
            + total_grid_energy_cost
            + total_holding_cost
            + total_solar_waste_cost
        ),
    }

    validation = {
        "Battery never exceeds maximum capacity":
            results["Ending Battery Energy (kWh)"].max() <= config.battery_capacity + 1e-6,
        "Battery never goes below minimum energy":
            results["Ending Battery Energy (kWh)"].min() >= config.minimum_energy - 1e-6,
        "Battery energy remains non-negative":
            results["Ending Battery Energy (kWh)"].min() >= 0,
        "Solar generation is non-negative":
            results["Solar Generation (kWh)"].min() >= 0,
        "Energy demand is non-negative":
            results["Energy Demand (kWh)"].min() >= 0,
        "Grid backup is non-negative":
            results["Grid Backup (kWh)"].min() >= 0,
        "Simulation contains all expected days":
            len(results) == total_days,
    }

    return results, summary, validation