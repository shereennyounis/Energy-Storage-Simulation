from config import EnergyConfig
from energyModels import calculate_solar_power, calculate_demand


def simulate_hour(
    hour: int,
    battery_energy: float,
    demand_multiplier: float,
    config: EnergyConfig,
) -> dict:
    solar_energy = calculate_solar_power(hour, config)
    demand_energy = calculate_demand(hour, config, demand_multiplier)

    remaining_solar = solar_energy
    remaining_demand = demand_energy

    solar_direct = min(remaining_solar, remaining_demand)
    remaining_solar -= solar_direct
    remaining_demand -= solar_direct

    available_space = max(0.0, config.battery_capacity - battery_energy)
    max_charge_input = available_space / config.charging_efficiency
    solar_charge_input = min(remaining_solar, max_charge_input)
    solar_stored_energy = solar_charge_input * config.charging_efficiency

    battery_energy += solar_stored_energy
    remaining_solar -= solar_charge_input
    solar_wasted = max(0.0, remaining_solar)

    available_battery_energy = max(0.0, battery_energy - config.minimum_energy)
    max_deliverable_energy = available_battery_energy * config.discharging_efficiency
    battery_delivered = min(remaining_demand, max_deliverable_energy)
    withdrawal_energy = battery_delivered / config.discharging_efficiency

    battery_energy -= withdrawal_energy
    remaining_demand -= battery_delivered

    grid_backup = max(0.0, remaining_demand)

    battery_energy = max(
        config.minimum_energy,
        min(config.battery_capacity, battery_energy),
    )

    return {
        "battery_energy": battery_energy,
        "solar_energy": solar_energy,
        "demand_energy": demand_energy,
        "solar_direct": solar_direct,
        "solar_charge_input": solar_charge_input,
        "solar_stored_energy": solar_stored_energy,
        "solar_wasted": solar_wasted,
        "battery_delivered": battery_delivered,
        "withdrawal_energy": withdrawal_energy,
        "grid_backup": grid_backup,
    }