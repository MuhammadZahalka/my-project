from math import ceil, floor


def mutant_1(hours: float) -> int:
    if hours < 0 or hours > 24:
        raise ValueError("Invalid parking duration")

    return min(30, 5 * floor(hours))


def mutant_2(hours: float) -> int:
    if hours < 0 or hours > 24:
        raise ValueError("Invalid parking duration")

    return 5 * ceil(hours)


def mutant_3(hours: float) -> int:
    if hours < 0 or hours >= 24:
        raise ValueError("Invalid parking duration")

    return min(30, 5 * ceil(hours))