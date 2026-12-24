"""Rock-Paper-Scissors Game using Python.

Features clear instructions, random computer selection, win/lose/tie logic,
score tracking across multiple rounds, and a play-again loop.
"""

from __future__ import annotations

import random

CHOICES = ("rock", "paper", "scissors")
ALIASES = {
    "1": "rock",
    "r": "rock",
    "rock": "rock",
    "2": "paper",
    "p": "paper",
    "paper": "paper",
    "3": "scissors",
    "s": "scissors",
    "scissor": "scissors",
    "scissors": "scissors",
}
BEATS = {
    "rock": "scissors",
    "scissors": "paper",
    "paper": "rock",
}


def determine_winner(user_choice: str, computer_choice: str) -> str:
    """Return 'win', 'lose', or 'tie' from the user's perspective."""
    if user_choice == computer_choice:
        return "tie"
    if BEATS[user_choice] == computer_choice:
        return "win"
    return "lose"


def prompt_user_choice() -> str:
    """Prompt the user until a valid choice is entered."""
    print(
        "\nChoose your move:\n"
        "  1. Rock     (r)\n"
        "  2. Paper    (p)\n"
        "  3. Scissors (s)"
    )
    while True:
        raw = input("Your choice: ").strip().lower()
        choice = ALIASES.get(raw)
        if choice is not None:
            return choice
        print("Invalid choice. Please enter rock/paper/scissors, r/p/s, or 1/2/3.")


def prompt_play_again() -> bool:
    """Ask the user if they want to play another round."""
    while True:
        raw = input("\nPlay another round? [y/n]: ").strip().lower()
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("Please enter 'y' or 'n'.")


def print_scoreboard(user_score: int, computer_score: int, ties: int) -> None:
    rounds = user_score + computer_score + ties
    print(
        f"Scoreboard ({rounds} round{'s' if rounds != 1 else ''}): "
        f"You {user_score}  |  Computer {computer_score}  |  Ties {ties}"
    )


def main() -> None:
    print("=" * 42)
    print("       ROCK  -  PAPER  -  SCISSORS")
    print("=" * 42)
    print("Rules: Rock beats Scissors, Scissors beat")
    print("       Paper, and Paper beats Rock.")

    user_score = 0
    computer_score = 0
    ties = 0

    while True:
        user_choice = prompt_user_choice()
        computer_choice = random.choice(CHOICES)
        outcome = determine_winner(user_choice, computer_choice)

        print(f"\nYou chose     : {user_choice.capitalize()}")
        print(f"Computer chose: {computer_choice.capitalize()}")

        if outcome == "win":
            user_score += 1
            print(f"Result        : You win! {user_choice.capitalize()} beats {computer_choice}.")
        elif outcome == "lose":
            computer_score += 1
            print(
                f"Result        : You lose! {computer_choice.capitalize()} beats {user_choice}."
            )
        else:
            ties += 1
            print("Result        : It's a tie!")

        print_scoreboard(user_score, computer_score, ties)

        if not prompt_play_again():
            print("\n" + "=" * 42)
            print("Final Summary")
            print_scoreboard(user_score, computer_score, ties)
            if user_score > computer_score:
                print("Overall winner: You! Great game!")
            elif computer_score > user_score:
                print("Overall winner: Computer. Better luck next time!")
            else:
                print("Overall result: It's a draw!")
            print("=" * 42)
            break


if __name__ == "__main__":
    main()
