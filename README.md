# CodSoft

Python internship projects created with the standard library.

## Projects

### 1. To-Do List Application (`todo_list.py`)
A To-Do List application built with Tkinter (GUI) and an optional command-line interface (`--cli`).

- Create, edit, and delete tasks
- Set priority (`High`, `Medium`, `Low`), category, and optional due date (`YYYY-MM-DD`)
- Mark tasks as completed or pending with live progress tracking
- Search and filter by status and priority
- Automatic persistence using `tasks.json`

```bash
# GUI mode
python todo_list.py

# Command-line mode
python todo_list.py --cli
```

### 2. Simple Calculator (`calculator.py`)
A command-line calculator supporting basic arithmetic operations with input validation and division-by-zero handling.

- Addition (`+`), Subtraction (`-`), Multiplication (`*`), Division (`/`)
- Accepts menu numbers (`1`-`4`) or operator symbols (`+`, `-`, `*`, `/`)
- Loops for repeated calculations

```bash
python calculator.py
```

### 3. Password Generator (`password_generator.py`)
A command-line password generator using Python's `secrets` module for strong randomness.

- Prompts for desired length and complexity (Simple, Medium, Strong, or Custom)
- Guarantees at least one character from each selected character set
- Displays the generated password along with a strength rating

```bash
python password_generator.py
```

### 4. Rock-Paper-Scissors (`rock_paper_scissors.py`)
A command-line Rock-Paper-Scissors game with random computer moves and score tracking.

- Accepts full names (`rock`/`paper`/`scissors`), short letters (`r`/`p`/`s`), or numbers (`1`/`2`/`3`)
- Displays both choices, round outcome (win/lose/tie), and a running scoreboard
- Supports playing multiple rounds with a final summary on exit

```bash
python rock_paper_scissors.py
```

### 5. Contact Book (`contact_book.py`)
A Contact Book application built with Tkinter (GUI) and an optional command-line interface (`--cli`).

- Store name, phone number, email, and address
- Add, view, search (by name or phone), update, and delete contacts
- Automatic persistence using `contacts.json`

```bash
# GUI mode
python contact_book.py

# Command-line mode
python contact_book.py --cli
```
