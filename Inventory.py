from config import EnergyConfig
from energyModels import generate_lead_time

def receive_due_orders(
    day: int,
    battery_energy: float,
    pending_orders: list,
    config: EnergyConfig,
) -> dict:
    remaining_orders = []
    daily_grid_received = 0.0
    daily_grid_stored = 0.0
    daily_grid_waste = 0.0
    grid_energy_cost = 0.0

    for order in pending_orders:
        if order["arrival_day"] <= day:
            received_quantity = order["quantity"]
            daily_grid_received += received_quantity
            grid_energy_cost += received_quantity * config.grid_energy_price

            available_space = max(0.0, config.battery_capacity - battery_energy)
            max_grid_input = available_space / config.charging_efficiency
            accepted_grid_input = min(received_quantity, max_grid_input)
            stored_grid_energy = accepted_grid_input * config.charging_efficiency

            battery_energy += stored_grid_energy
            daily_grid_stored += stored_grid_energy
            daily_grid_waste += (received_quantity - accepted_grid_input)
        else:
            remaining_orders.append(order)

    return {
        "battery_energy": battery_energy,
        "pending_orders": remaining_orders,
        "daily_grid_received": daily_grid_received,
        "daily_grid_stored": daily_grid_stored,
        "daily_grid_waste": daily_grid_waste,
        "grid_energy_cost": grid_energy_cost,
    }


def evaluate_periodic_review(
    day: int,
    battery_energy: float,
    pending_orders: list,
    rng,
    config: EnergyConfig,
) -> dict:
    review_day = (day % config.review_period_N == 0)
    order_quantity = 0.0
    lead_time_digit = None
    lead_time = None
    expected_arrival_day = None
    order_placed = False

    outstanding_before_order = sum(order["quantity"] for order in pending_orders)
    energy_position = battery_energy + outstanding_before_order

    if review_day:
        order_quantity = max(0.0, config.target_level_M - energy_position)

        if order_quantity > 0:
            lead_time_digit, lead_time = generate_lead_time(rng)
            expected_arrival_day = day + lead_time

            pending_orders.append({
                "quantity": order_quantity,
                "arrival_day": expected_arrival_day,
            })
            energy_position += order_quantity
            order_placed = True

    outstanding_orders = sum(order["quantity"] for order in pending_orders)

    return {
        "review_day": review_day,
        "energy_position": energy_position,
        "order_quantity": order_quantity,
        "lead_time_digit": lead_time_digit,
        "lead_time": lead_time,
        "expected_arrival_day": expected_arrival_day,
        "outstanding_orders": outstanding_orders,
        "order_placed": order_placed,
    }