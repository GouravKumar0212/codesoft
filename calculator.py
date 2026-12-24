"""Simple Calculator using Python.

Prompts the user for two numbers and an arithmetic operation choice,
performs the calculation, and displays the result.
"""

from __future__ import annotations


def calculate(num1: float, num2: float, choice: str) -> tuple[str, float]:
    """Perform the selected arithmetic operation and return (symbol, result)."""
    op = choice.strip()
    if op in ("1", "+"):
        return "+", num1 + num2
    if op in ("2", "-"):
        return "-", num1 - num2
    if op in ("3", "*", "x", "X"):
        return "*", num1 * num2
    if op in ("4", "/"):
        if num2 == 0:
            raise ZeroDivisionError("Cannot divide by zero.")
        return "/", num1 / num2
    raise ValueError("Invalid operation choice. Please choose 1-4 or +, -, *, /.")


def format_number(value: float) -> str:
    """Format whole numbers without trailing .0 for cleaner display."""
    if value.is_integer():
        return str(int(value))
    return f"{value:g}"


def prompt_number(prompt: str) -> float:
    """Repeatedly prompt until the user enters a valid number."""
    while True:
        raw = input(prompt).strip()
        try:
            return float(raw)
        except ValueError:
            print("Invalid input. Please enter a valid number.")


def main() -> None:
    print("=== Simple Calculator ===")
    menu = (
        "\nChoose an operation:\n"
        "  1. Addition (+)\n"
        "  2. Subtraction (-)\n"
        "  3. Multiplication (*)\n"
        "  4. Division (/)\n"
    )

    while True:
        num1 = prompt_number("\nEnter the first number: ")
        num2 = prompt_number("Enter the second number: ")
        print(menu)
        choice = input("Enter operation (1-4 or +, -, *, /): ").strip()

        try:
            symbol, result = calculate(num1, num2, choice)
            print(
                f"\nResult: {format_number(num1)} {symbol} {format_number(num2)} "
                f"= {format_number(result)}"
            )
        except (ValueError, ZeroDivisionError) as exc:
            print(f"\nError: {exc}")

        again = input("\nDo another calculation? (y/n): ").strip().lower()
        if again not in ("y", "yes"):
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
