from __future__ import annotations

import math


def add(a: float, b: float) -> float:
    return a + b


def subtract(a: float, b: float) -> float:
    return a - b


def multiply(a: float, b: float) -> float:
    return a * b


def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def power(base: float, exponent: float) -> float:
    return base**exponent


def factorial(n: int) -> int:
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("Factorial requires a non-negative integer")
    return math.factorial(n)


def fibonacci(n: int) -> list[int]:
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("Fibonacci count must be a non-negative integer")
    seq: list[int] = []
    a, b = 0, 1
    for _ in range(n):
        seq.append(a)
        a, b = b, a + b
    return seq


def mean(values: list[float]) -> float:
    if not values:
        raise ValueError("Cannot compute mean of an empty list")
    return sum(values) / len(values)
