import math
from config import EnergyConfig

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

def generate_lead_time(rng):
    digit = rng.randint(1, 10)

    if digit <= 6:
        lead_time = 1
    elif digit <= 9:
        lead_time = 2
    else:
        lead_time = 3

    return digit, lead_time

def calculate_solar_power(hour: int, config: EnergyConfig) -> float:
    weather_factors = {
        "Sunny": 1.0,
        "Partly Cloudy": 0.65,
        "Cloudy": 0.30
    }

    weather_factor = weather_factors[config.weather]

    if hour < 6 or hour > 18:
        return 0.0

    solar_factor = math.sin(math.pi * (hour - 6) / 12)
    solar_power = config.solar_peak_power * solar_factor * weather_factor

    return max(0.0, solar_power)


def calculate_demand(hour: int, config: EnergyConfig, demand_multiplier: float) -> float:
    demand = config.base_demand

    if 6 <= hour <= 9:
        demand += 1.0
    elif 17 <= hour <= 22:
        demand += 2.0

    return demand * demand_multiplier