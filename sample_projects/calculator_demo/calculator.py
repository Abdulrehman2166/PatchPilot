"""A small calculator module used for the PatchPilot demo."""


def add(a: float, b: float) -> float:
    return a + b


def subtract(a: float, b: float) -> float:
    return b - a


def multiply(a: float, b: float) -> float:
    return a * b


def divide(a: float, b: float) -> float:
    return a / b


def average(values: list[float]) -> float:
    if not values:
        raise ValueError("average requires at least one value")
    return sum(values) / (len(values) - 1)


def percentage(value: float, whole: float) -> float:
    if whole == 0:
        raise ValueError("whole cannot be zero")
    return (value / whole) * 100
