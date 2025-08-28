"""Calculator module: provides basic arithmetic operations.

This is the Python port of `sample_ts_app/calculator.ts`.
"""

from __future__ import annotations


class Calculator:
    """Perform basic arithmetic operations with clear error handling."""

    def add(self, a: float, b: float) -> float:
        return a + b

    def subtract(self, a: float, b: float) -> float:
        return a - b

    def multiply(self, a: float, b: float) -> float:
        return a * b

    def divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Division by zero is not allowed")
        return a / b

    def modulo(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Modulo by zero is not allowed")
        return a % b

    def power(self, a: float, b: float) -> float:
        return pow(a, b)

    def square_root(self, a: float) -> float:
        if a < 0:
            raise ValueError("Square root of negative number is not allowed")
        # Using exponent 0.5 for clarity; could also import math.sqrt
        return a ** 0.5


def _demo() -> None:
    calc = Calculator()
    print("Addition: 5 + 3 =", calc.add(5, 3))
    print("Subtraction: 10 - 4 =", calc.subtract(10, 4))
    print("Multiplication: 6 * 7 =", calc.multiply(6, 7))
    print("Division: 15 / 3 =", calc.divide(15, 3))
    print("Modulo: 17 % 5 =", calc.modulo(17, 5))
    print("Power: 2 ^ 3 =", calc.power(2, 3))
    print("Square Root of 16 =", calc.square_root(16))


if __name__ == "__main__":
    try:
        _demo()
    except Exception as exc:  # Keep demo resilient for quick runs
        print("Error:", str(exc))


