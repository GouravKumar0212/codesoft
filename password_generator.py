"""Password Generator using Python.

Generates strong, cryptographically random passwords based on user-specified
length and complexity using the standard-library ``secrets`` module.
"""

from __future__ import annotations

import secrets
import string

_RNG = secrets.SystemRandom()


def generate_password(
    length: int,
    *,
    use_lower: bool = True,
    use_upper: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
) -> str:
    """Generate a random password matching the requested length and complexity."""
    pools: list[str] = []
    if use_lower:
        pools.append(string.ascii_lowercase)
    if use_upper:
        pools.append(string.ascii_uppercase)
    if use_digits:
        pools.append(string.digits)
    if use_symbols:
        pools.append(string.punctuation)

    if not pools:
        raise ValueError("At least one character type must be selected.")
    if length < len(pools):
        raise ValueError(
            f"Password length must be at least {len(pools)} for the selected complexity."
        )

    # Guarantee at least one character from each chosen character set.
    chars = [secrets.choice(pool) for pool in pools]
    combined = "".join(pools)
    chars.extend(secrets.choice(combined) for _ in range(length - len(chars)))
    _RNG.shuffle(chars)
    return "".join(chars)


def estimate_strength(password: str) -> str:
    """Return a simple strength label for the generated password."""
    score = 0
    if len(password) >= 8:
        score += 1
    if len(password) >= 12:
        score += 1
    if len(password) >= 16:
        score += 1
    if any(c.islower() for c in password):
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in string.punctuation for c in password):
        score += 1

    if score <= 3:
        return "Weak"
    if score <= 4:
        return "Moderate"
    if score <= 5:
        return "Strong"
    return "Very Strong"


def prompt_length() -> int:
    """Prompt the user until a valid positive password length is entered."""
    while True:
        raw = input("\nEnter desired password length (e.g., 12): ").strip()
        try:
            length = int(raw)
        except ValueError:
            print("Invalid input. Please enter a whole number.")
            continue
        if length < 4:
            print("Please enter a length of at least 4 characters.")
            continue
        return length


def prompt_yes_no(prompt: str, default: bool = True) -> bool:
    """Prompt for a yes/no answer with a default."""
    suffix = " [Y/n]: " if default else " [y/N]: "
    while True:
        raw = input(prompt + suffix).strip().lower()
        if not raw:
            return default
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("Please enter 'y' or 'n'.")


def prompt_complexity() -> dict[str, bool]:
    """Ask the user to pick a complexity preset or custom character sets."""
    print(
        "\nSelect password complexity:\n"
        "  1. Simple  (lowercase + uppercase)\n"
        "  2. Medium  (letters + digits)\n"
        "  3. Strong  (letters + digits + symbols)\n"
        "  4. Custom  (choose character types)\n"
    )
    while True:
        choice = input("Enter choice (1-4, default 3): ").strip() or "3"
        if choice == "1":
            return {
                "use_lower": True,
                "use_upper": True,
                "use_digits": False,
                "use_symbols": False,
            }
        if choice == "2":
            return {
                "use_lower": True,
                "use_upper": True,
                "use_digits": True,
                "use_symbols": False,
            }
        if choice == "3":
            return {
                "use_lower": True,
                "use_upper": True,
                "use_digits": True,
                "use_symbols": True,
            }
        if choice == "4":
            opts = {
                "use_lower": prompt_yes_no("Include lowercase letters (a-z)?", True),
                "use_upper": prompt_yes_no("Include uppercase letters (A-Z)?", True),
                "use_digits": prompt_yes_no("Include digits (0-9)?", True),
                "use_symbols": prompt_yes_no("Include symbols (!@#$...)?", True),
            }
            if not any(opts.values()):
                print("Please select at least one character type.")
                continue
            return opts
        print("Invalid choice. Please enter 1, 2, 3, or 4.")


def main() -> None:
    print("=== Password Generator ===")
    while True:
        length = prompt_length()
        options = prompt_complexity()
        try:
            password = generate_password(length, **options)
        except ValueError as exc:
            print(f"\nError: {exc}")
            continue

        strength = estimate_strength(password)
        print(f"\nGenerated Password: {password}")
        print(f"Length: {len(password)} | Strength: {strength}")

        if not prompt_yes_no("\nGenerate another password?", default=False):
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
