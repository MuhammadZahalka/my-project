def shipping_cost(weight: float) -> int:
    if weight <= 0:
        raise ValueError("Weight must be positive")

    if weight <= 1:
        return 10

    if weight <= 5:
        return 20

    if weight <= 10:
        return 35

    return 50