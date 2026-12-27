from math import ceil


def parking_fee(hours: float) -> int:
    if hours < 0 or hours > 24:
        raise ValueError("Invalid parking duration")

    return min(30, 5 * ceil(hours))