import pytest

from calc import (
    add,
    divide,
    factorial,
    fibonacci,
    mean,
    multiply,
    power,
    subtract,
)


def test_basic_arithmetic():
    assert add(2, 3) == 5
    assert subtract(10, 4) == 6
    assert multiply(3, 5) == 15
    assert divide(10, 2) == 5


def test_divide_by_zero():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(10, 0)


def test_power_and_factorial():
    assert power(2, 4) == 16
    assert factorial(0) == 1
    assert factorial(5) == 120
    with pytest.raises(ValueError):
        factorial(-1)
    with pytest.raises(ValueError):
        factorial(True)


def test_fibonacci_and_mean():
    assert fibonacci(0) == []
    assert fibonacci(6) == [0, 1, 1, 2, 3, 5]
    assert mean([2, 4, 6]) == 4
    with pytest.raises(ValueError):
        mean([])
