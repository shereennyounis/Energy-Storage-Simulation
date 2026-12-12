from dataclasses import dataclass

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


def validate_config(config: EnergyConfig) -> list[str]:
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