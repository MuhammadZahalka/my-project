def mutant_1(a: float, b: float, c: float) -> str:
    if a <= 0 or b <= 0 or c <= 0:
        raise ValueError("Sides must be positive")

    if a + b < c or a + c < b or b + c < a:
        raise ValueError("Invalid triangle")

    if a == b == c:
        return "equilateral"

    if a == b or b == c or a == c:
        return "isosceles"

    return "scalene"


def mutant_2(a: float, b: float, c: float) -> str:
    if a <= 0 or b <= 0 or c <= 0:
        raise ValueError("Sides must be positive")

    if a + b <= c or a + c <= b or b + c <= a:
        raise ValueError("Invalid triangle")

    if a == b or b == c or a == c:
        return "isosceles"

    if a == b == c:
        return "equilateral"

    return "scalene"


def mutant_3(a: float, b: float, c: float) -> str:
    if a <= 0 or b <= 0 or c <= 0:
        raise ValueError("Sides must be positive")

    if a + b <= c or a + c <= b or b + c <= a:
        raise ValueError("Invalid triangle")

    if a == b == c:
        return "equilateral"

    if a == b or b == c:
        return "isosceles"

    return "scalene"