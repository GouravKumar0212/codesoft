"""To-Do List Application using Python and Tkinter.

Allows users to create, update, delete, search, filter, and track tasks
with persistent JSON storage.
"""

from __future__ import annotations

import json
import sys
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Any

DATA_FILE = Path(__file__).with_name("tasks.json")
PRIORITIES = ("High", "Medium", "Low")
CATEGORIES = ("General", "Work", "Personal", "Study", "Shopping", "Health")
STATUS_FILTERS = ("All", "Pending", "Completed")


class TaskManager:
    """Handles task storage, CRUD operations, filtering, and statistics."""

    def __init__(self, data_file: Path = DATA_FILE) -> None:
        self.data_file = data_file
        self.tasks: list[dict[str, Any]] = []
        self.load()

    def load(self) -> None:
        """Load tasks from the JSON data file."""
        if not self.data_file.exists():
            self.tasks = []
            return
        try:
            content = json.loads(self.data_file.read_text(encoding="utf-8"))
            if isinstance(content, list):
                self.tasks = content
            else:
                self.tasks = []
        except (OSError, json.JSONDecodeError):
            self.tasks = []

    def save(self) -> None:
        """Persist current tasks to the JSON data file."""
        self.data_file.write_text(
            json.dumps(self.tasks, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def _next_id(self) -> int:
        if not self.tasks:
            return 1
        return max(int(t.get("id", 0)) for t in self.tasks) + 1

    def add_task(
        self,
        title: str,
        priority: str = "Medium",
        category: str = "General",
        due_date: str = "",
    ) -> dict[str, Any]:
        """Create a new task and save it."""
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Task title cannot be empty.")
        if priority not in PRIORITIES:
            priority = "Medium"
        clean_due = due_date.strip()
        if clean_due:
            self._validate_date(clean_due)

        task: dict[str, Any] = {
            "id": self._next_id(),
            "title": clean_title,
            "priority": priority,
            "category": category.strip() or "General",
            "due_date": clean_due,
            "completed": False,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.tasks.append(task)
        self.save()
        return task

    def get_task(self, task_id: int) -> dict[str, Any] | None:
        """Return a task by ID, or None if not found."""
        for task in self.tasks:
            if int(task.get("id", -1)) == task_id:
                return task
        return None

    def update_task(
        self,
        task_id: int,
        title: str,
        priority: str,
        category: str,
        due_date: str,
        completed: bool | None = None,
    ) -> dict[str, Any]:
        """Update fields of an existing task."""
        task = self.get_task(task_id)
        if task is None:
            raise KeyError(f"Task #{task_id} not found.")
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Task title cannot be empty.")
        if priority not in PRIORITIES:
            priority = "Medium"
        clean_due = due_date.strip()
        if clean_due:
            self._validate_date(clean_due)

        task["title"] = clean_title
        task["priority"] = priority
        task["category"] = category.strip() or "General"
        task["due_date"] = clean_due
        if completed is not None:
            task["completed"] = bool(completed)
        self.save()
        return task

    def toggle_task(self, task_id: int) -> dict[str, Any]:
        """Toggle the completed state of a task."""
        task = self.get_task(task_id)
        if task is None:
            raise KeyError(f"Task #{task_id} not found.")
        task["completed"] = not bool(task.get("completed", False))
        self.save()
        return task

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID. Returns True if removed."""
        before = len(self.tasks)
        self.tasks = [t for t in self.tasks if int(t.get("id", -1)) != task_id]
        if len(self.tasks) != before:
            self.save()
            return True
        return False

    def clear_completed(self) -> int:
        """Remove all completed tasks and return the count removed."""
        before = len(self.tasks)
        self.tasks = [t for t in self.tasks if not t.get("completed", False)]
        removed = before - len(self.tasks)
        if removed:
            self.save()
        return removed

    def filter_tasks(
        self,
        status: str = "All",
        priority: str = "All",
        query: str = "",
    ) -> list[dict[str, Any]]:
        """Filter tasks by status, priority, and search query."""
        q = query.strip().lower()
        priority_rank = {"High": 0, "Medium": 1, "Low": 2}
        results: list[dict[str, Any]] = []

        for task in self.tasks:
            is_done = bool(task.get("completed", False))
            if status == "Pending" and is_done:
                continue
            if status == "Completed" and not is_done:
                continue
            if priority != "All" and task.get("priority") != priority:
                continue
            if q:
                haystack = (
                    f"{task.get('title', '')} {task.get('category', '')} "
                    f"{task.get('due_date', '')}"
                ).lower()
                if q not in haystack:
                    continue
            results.append(task)

        results.sort(
            key=lambda t: (
                bool(t.get("completed", False)),
                priority_rank.get(str(t.get("priority", "Medium")), 1),
                str(t.get("due_date") or "9999-99-99"),
                int(t.get("id", 0)),
            )
        )
        return results

    def stats(self) -> dict[str, int]:
        """Return summary statistics for all tasks."""
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.get("completed", False))
        pending = total - completed
        return {"total": total, "pending": pending, "completed": completed}

    @staticmethod
    def _validate_date(value: str) -> None:
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Due date must be in YYYY-MM-DD format.") from exc


class EditTaskDialog(tk.Toplevel):
    """Modal dialog for editing an existing task."""

    def __init__(
        self,
        parent: tk.Tk,
        task: dict[str, Any],
        on_save: Any,
    ) -> None:
        super().__init__(parent)
        self.task = task
        self.on_save = on_save
        self.title(f"Edit Task #{task['id']}")
        self.resizable(False, False)
        self.configure(bg="#F8FAFC")
        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self._center_on_parent(parent)

    def _build_ui(self) -> None:
        frame = ttk.Frame(self, padding=18)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Title:").grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.title_var = tk.StringVar(value=str(self.task.get("title", "")))
        title_entry = ttk.Entry(frame, textvariable=self.title_var, width=42)
        title_entry.grid(row=0, column=1, sticky="ew", pady=(0, 8), padx=(10, 0))
        title_entry.focus_set()
        title_entry.select_range(0, tk.END)

        ttk.Label(frame, text="Priority:").grid(row=1, column=0, sticky="w", pady=(0, 6))
        self.priority_var = tk.StringVar(value=str(self.task.get("priority", "Medium")))
        ttk.Combobox(
            frame,
            textvariable=self.priority_var,
            values=PRIORITIES,
            state="readonly",
            width=18,
        ).grid(row=1, column=1, sticky="w", pady=(0, 8), padx=(10, 0))

        ttk.Label(frame, text="Category:").grid(row=2, column=0, sticky="w", pady=(0, 6))
        self.category_var = tk.StringVar(value=str(self.task.get("category", "General")))
        ttk.Combobox(
            frame,
            textvariable=self.category_var,
            values=CATEGORIES,
            width=18,
        ).grid(row=2, column=1, sticky="w", pady=(0, 8), padx=(10, 0))

        ttk.Label(frame, text="Due Date:").grid(row=3, column=0, sticky="w", pady=(0, 6))
        due_frame = ttk.Frame(frame)
        due_frame.grid(row=3, column=1, sticky="w", pady=(0, 8), padx=(10, 0))
        self.due_var = tk.StringVar(value=str(self.task.get("due_date", "")))
        ttk.Entry(due_frame, textvariable=self.due_var, width=18).pack(side=tk.LEFT)
        ttk.Label(due_frame, text="  (YYYY-MM-DD, optional)", foreground="#64748B").pack(
            side=tk.LEFT
        )

        self.completed_var = tk.BooleanVar(value=bool(self.task.get("completed", False)))
        ttk.Checkbutton(
            frame,
            text="Mark as completed",
            variable=self.completed_var,
        ).grid(row=4, column=1, sticky="w", pady=(2, 12), padx=(10, 0))

        btn_row = ttk.Frame(frame)
        btn_row.grid(row=5, column=0, columnspan=2, sticky="e")
        ttk.Button(btn_row, text="Cancel", command=self.destroy).pack(
            side=tk.RIGHT, padx=(8, 0)
        )
        ttk.Button(
            btn_row,
            text="Save Changes",
            style="Accent.TButton",
            command=self._handle_save,
        ).pack(side=tk.RIGHT)

        self.bind("<Return>", lambda _e: self._handle_save())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _center_on_parent(self, parent: tk.Tk) -> None:
        self.update_idletasks()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        w = self.winfo_width()
        h = self.winfo_height()
        x = px + max((pw - w) // 2, 0)
        y = py + max((ph - h) // 2, 0)
        self.geometry(f"+{x}+{y}")

    def _handle_save(self) -> None:
        try:
            self.on_save(
                task_id=int(self.task["id"]),
                title=self.title_var.get(),
                priority=self.priority_var.get(),
                category=self.category_var.get(),
                due_date=self.due_var.get(),
                completed=self.completed_var.get(),
            )
        except (ValueError, KeyError) as exc:
            messagebox.showerror("Invalid Input", str(exc), parent=self)
            return
        self.destroy()


class TodoApp:
    """Tkinter GUI for the To-Do List application."""

    def __init__(self, root: tk.Tk, manager: TaskManager | None = None) -> None:
        self.root = root
        self.manager = manager or TaskManager()

        self.root.title("To-Do List Manager")
        self.root.geometry("940x640")
        self.root.minsize(780, 520)
        self.root.configure(bg="#F1F5F9")

        self._configure_styles()
        self._build_ui()
        self.refresh_tasks()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        base_font = ("Segoe UI", 10)
        style.configure(".", font=base_font, background="#F1F5F9", foreground="#0F172A")
        style.configure("Card.TFrame", background="#FFFFFF")
        style.configure("Header.TFrame", background="#1E293B")
        style.configure(
            "HeaderTitle.TLabel",
            background="#1E293B",
            foreground="#FFFFFF",
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "HeaderSub.TLabel",
            background="#1E293B",
            foreground="#CBD5E1",
            font=("Segoe UI", 10),
        )
        style.configure(
            "StatNum.TLabel",
            background="#FFFFFF",
            foreground="#1E293B",
            font=("Segoe UI", 16, "bold"),
        )
        style.configure(
            "StatLabel.TLabel",
            background="#FFFFFF",
            foreground="#64748B",
            font=("Segoe UI", 9),
        )
        style.configure(
            "CardTitle.TLabel",
            background="#FFFFFF",
            foreground="#334155",
            font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "Accent.TButton",
            background="#2563EB",
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 6),
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#1D4ED8"), ("pressed", "#1E40AF")],
            foreground=[("active", "#FFFFFF")],
        )
        style.configure(
            "Danger.TButton",
            background="#DC2626",
            foreground="#FFFFFF",
            padding=(12, 6),
        )
        style.map(
            "Danger.TButton",
            background=[("active", "#B91C1C"), ("pressed", "#991B1B")],
            foreground=[("active", "#FFFFFF")],
        )
        style.configure(
            "Treeview",
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground="#0F172A",
            rowheight=32,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground="#1E293B",
            font=("Segoe UI", 10, "bold"),
            padding=(8, 6),
        )
        style.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#1E3A8A")],
        )
        style.configure(
            "Progress.Horizontal.TProgressbar",
            troughcolor="#334155",
            background="#22C55E",
            thickness=8,
        )

    def _build_ui(self) -> None:
        # Header
        header = ttk.Frame(self.root, style="Header.TFrame", padding=(24, 16))
        header.pack(fill=tk.X)

        left_header = ttk.Frame(header, style="Header.TFrame")
        left_header.pack(side=tk.LEFT, fill=tk.Y)
        ttk.Label(left_header, text="To-Do List Manager", style="HeaderTitle.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            left_header,
            text="Create, update, organize, and track your daily tasks",
            style="HeaderSub.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        right_header = ttk.Frame(header, style="Header.TFrame")
        right_header.pack(side=tk.RIGHT, fill=tk.Y)
        self.progress_label = ttk.Label(
            right_header,
            text="0% completed",
            style="HeaderSub.TLabel",
        )
        self.progress_label.pack(anchor="e")
        self.progress_var = tk.DoubleVar(value=0.0)
        ttk.Progressbar(
            right_header,
            variable=self.progress_var,
            maximum=100.0,
            length=180,
            style="Progress.Horizontal.TProgressbar",
        ).pack(anchor="e", pady=(6, 0))

        # Main container
        container = ttk.Frame(self.root, padding=(20, 14))
        container.pack(fill=tk.BOTH, expand=True)

        # Stats row
        stats_row = ttk.Frame(container)
        stats_row.pack(fill=tk.X, pady=(0, 12))
        self.total_var = tk.StringVar(value="0")
        self.pending_var = tk.StringVar(value="0")
        self.completed_var = tk.StringVar(value="0")

        for idx, (label, var, color) in enumerate(
            (
                ("Total Tasks", self.total_var, "#2563EB"),
                ("Pending", self.pending_var, "#D97706"),
                ("Completed", self.completed_var, "#16A34A"),
            )
        ):
            card = tk.Frame(
                stats_row,
                bg="#FFFFFF",
                highlightbackground="#CBD5E1",
                highlightthickness=1,
            )
            card.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 8, 0))
            stats_row.columnconfigure(idx, weight=1)
            accent = tk.Frame(card, bg=color, width=5)
            accent.pack(side=tk.LEFT, fill=tk.Y)
            inner = ttk.Frame(card, style="Card.TFrame", padding=(12, 8))
            inner.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            ttk.Label(inner, textvariable=var, style="StatNum.TLabel").pack(anchor="w")
            ttk.Label(inner, text=label, style="StatLabel.TLabel").pack(anchor="w")

        # Add task card
        add_card = tk.Frame(
            container,
            bg="#FFFFFF",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
        )
        add_card.pack(fill=tk.X, pady=(0, 12))
        add_inner = ttk.Frame(add_card, style="Card.TFrame", padding=12)
        add_inner.pack(fill=tk.X)

        ttk.Label(add_inner, text="Add New Task", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=5, sticky="w", pady=(0, 8)
        )

        self.new_title_var = tk.StringVar()
        self.new_priority_var = tk.StringVar(value="Medium")
        self.new_category_var = tk.StringVar(value="General")
        self.new_due_var = tk.StringVar()

        ttk.Label(add_inner, text="Task", background="#FFFFFF").grid(
            row=1, column=0, sticky="w"
        )
        ttk.Label(add_inner, text="Priority", background="#FFFFFF").grid(
            row=1, column=1, sticky="w", padx=(10, 0)
        )
        ttk.Label(add_inner, text="Category", background="#FFFFFF").grid(
            row=1, column=2, sticky="w", padx=(10, 0)
        )
        ttk.Label(add_inner, text="Due (YYYY-MM-DD)", background="#FFFFFF").grid(
            row=1, column=3, sticky="w", padx=(10, 0)
        )

        title_entry = ttk.Entry(add_inner, textvariable=self.new_title_var)
        title_entry.grid(row=2, column=0, sticky="ew", pady=(3, 0))
        title_entry.bind("<Return>", lambda _e: self.add_task())
        add_inner.columnconfigure(0, weight=1)

        ttk.Combobox(
            add_inner,
            textvariable=self.new_priority_var,
            values=PRIORITIES,
            state="readonly",
            width=10,
        ).grid(row=2, column=1, padx=(10, 0), pady=(3, 0))

        ttk.Combobox(
            add_inner,
            textvariable=self.new_category_var,
            values=CATEGORIES,
            width=12,
        ).grid(row=2, column=2, padx=(10, 0), pady=(3, 0))

        due_entry = ttk.Entry(add_inner, textvariable=self.new_due_var, width=15)
        due_entry.grid(row=2, column=3, padx=(10, 0), pady=(3, 0))
        due_entry.bind("<Return>", lambda _e: self.add_task())

        ttk.Button(
            add_inner,
            text="+ Add Task",
            style="Accent.TButton",
            command=self.add_task,
        ).grid(row=2, column=4, padx=(12, 0), pady=(3, 0))

        # Filter / Search bar
        filter_bar = ttk.Frame(container)
        filter_bar.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(filter_bar, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_args: self.refresh_tasks())
        ttk.Entry(filter_bar, textvariable=self.search_var, width=28).pack(
            side=tk.LEFT, padx=(6, 16)
        )

        ttk.Label(filter_bar, text="Status:").pack(side=tk.LEFT)
        self.status_filter_var = tk.StringVar(value="All")
        status_cb = ttk.Combobox(
            filter_bar,
            textvariable=self.status_filter_var,
            values=STATUS_FILTERS,
            state="readonly",
            width=12,
        )
        status_cb.pack(side=tk.LEFT, padx=(6, 16))
        status_cb.bind("<<ComboboxSelected>>", lambda _e: self.refresh_tasks())

        ttk.Label(filter_bar, text="Priority:").pack(side=tk.LEFT)
        self.priority_filter_var = tk.StringVar(value="All")
        priority_cb = ttk.Combobox(
            filter_bar,
            textvariable=self.priority_filter_var,
            values=("All",) + PRIORITIES,
            state="readonly",
            width=10,
        )
        priority_cb.pack(side=tk.LEFT, padx=(6, 0))
        priority_cb.bind("<<ComboboxSelected>>", lambda _e: self.refresh_tasks())

        ttk.Button(
            filter_bar,
            text="Reset Filters",
            command=self.reset_filters,
        ).pack(side=tk.RIGHT)

        # Task table
        table_frame = tk.Frame(
            container,
            bg="#FFFFFF",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
        )
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        columns = ("status", "title", "priority", "category", "due", "created")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        self.tree.heading("status", text="Status")
        self.tree.heading("title", text="Task Title")
        self.tree.heading("priority", text="Priority")
        self.tree.heading("category", text="Category")
        self.tree.heading("due", text="Due Date")
        self.tree.heading("created", text="Created")

        self.tree.column("status", width=95, anchor="center", stretch=False)
        self.tree.column("title", width=340, anchor="w")
        self.tree.column("priority", width=90, anchor="center", stretch=False)
        self.tree.column("category", width=110, anchor="center", stretch=False)
        self.tree.column("due", width=110, anchor="center", stretch=False)
        self.tree.column("created", width=130, anchor="center", stretch=False)

        self.tree.tag_configure("high", foreground="#B91C1C")
        self.tree.tag_configure("medium", foreground="#B45309")
        self.tree.tag_configure("low", foreground="#15803D")
        self.tree.tag_configure("completed", foreground="#94A3B8")

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", lambda _e: self.edit_selected_task())
        self.tree.bind("<Delete>", lambda _e: self.delete_selected_task())
        self.tree.bind("<space>", lambda _e: self.toggle_selected_task())

        # Action bar
        action_bar = ttk.Frame(container)
        action_bar.pack(fill=tk.X)

        ttk.Button(
            action_bar,
            text="Toggle Complete",
            style="Accent.TButton",
            command=self.toggle_selected_task,
        ).pack(side=tk.LEFT)
        ttk.Button(
            action_bar,
            text="Edit Task",
            command=self.edit_selected_task,
        ).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(
            action_bar,
            text="Delete Task",
            style="Danger.TButton",
            command=self.delete_selected_task,
        ).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(
            action_bar,
            text="Clear Completed",
            command=self.clear_completed_tasks,
        ).pack(side=tk.RIGHT)

        # Status bar
        self.status_bar_var = tk.StringVar(
            value=f"Ready  |  Saved to {self.manager.data_file.name}"
        )
        ttk.Label(
            self.root,
            textvariable=self.status_bar_var,
            foreground="#475569",
            background="#E2E8F0",
            padding=(20, 6),
            font=("Segoe UI", 9),
        ).pack(fill=tk.X, side=tk.BOTTOM)

    def _selected_task_id(self) -> int | None:
        selection = self.tree.selection()
        if not selection:
            return None
        try:
            return int(selection[0])
        except ValueError:
            return None

    def add_task(self) -> None:
        try:
            task = self.manager.add_task(
                title=self.new_title_var.get(),
                priority=self.new_priority_var.get(),
                category=self.new_category_var.get(),
                due_date=self.new_due_var.get(),
            )
        except ValueError as exc:
            messagebox.showwarning("Cannot Add Task", str(exc), parent=self.root)
            return

        self.new_title_var.set("")
        self.new_due_var.set("")
        self.refresh_tasks()
        self.status_bar_var.set(f"Added task #{task['id']}: {task['title']}")

    def toggle_selected_task(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            messagebox.showinfo(
                "No Selection", "Please select a task first.", parent=self.root
            )
            return
        task = self.manager.toggle_task(task_id)
        state = "completed" if task["completed"] else "pending"
        self.refresh_tasks()
        self.status_bar_var.set(f"Marked '{task['title']}' as {state}.")

    def edit_selected_task(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            messagebox.showinfo(
                "No Selection", "Please select a task to edit.", parent=self.root
            )
            return
        task = self.manager.get_task(task_id)
        if task is None:
            return

        def _apply_update(**kwargs: Any) -> None:
            updated = self.manager.update_task(**kwargs)
            self.refresh_tasks()
            self.status_bar_var.set(f"Updated task #{updated['id']}: {updated['title']}")

        EditTaskDialog(self.root, task, _apply_update)

    def delete_selected_task(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            messagebox.showinfo(
                "No Selection", "Please select a task to delete.", parent=self.root
            )
            return
        task = self.manager.get_task(task_id)
        if task is None:
            return
        confirmed = messagebox.askyesno(
            "Delete Task",
            f"Are you sure you want to delete:\n\n\"{task['title']}\"?",
            parent=self.root,
        )
        if not confirmed:
            return
        self.manager.delete_task(task_id)
        self.refresh_tasks()
        self.status_bar_var.set(f"Deleted task #{task_id}.")

    def clear_completed_tasks(self) -> None:
        stats = self.manager.stats()
        if stats["completed"] == 0:
            messagebox.showinfo(
                "Nothing to Clear",
                "There are no completed tasks to clear.",
                parent=self.root,
            )
            return
        confirmed = messagebox.askyesno(
            "Clear Completed",
            f"Delete all {stats['completed']} completed task(s)?",
            parent=self.root,
        )
        if not confirmed:
            return
        removed = self.manager.clear_completed()
        self.refresh_tasks()
        self.status_bar_var.set(f"Cleared {removed} completed task(s).")

    def reset_filters(self) -> None:
        self.search_var.set("")
        self.status_filter_var.set("All")
        self.priority_filter_var.set("All")
        self.refresh_tasks()

    def refresh_tasks(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        tasks = self.manager.filter_tasks(
            status=self.status_filter_var.get(),
            priority=self.priority_filter_var.get(),
            query=self.search_var.get(),
        )

        for task in tasks:
            is_done = bool(task.get("completed", False))
            status_text = "Done" if is_done else "Pending"
            priority = str(task.get("priority", "Medium"))
            tag = "completed" if is_done else priority.lower()
            self.tree.insert(
                "",
                tk.END,
                iid=str(task["id"]),
                values=(
                    status_text,
                    task.get("title", ""),
                    priority,
                    task.get("category", "General"),
                    task.get("due_date", "") or "-",
                    task.get("created_at", ""),
                ),
                tags=(tag,),
            )

        stats = self.manager.stats()
        self.total_var.set(str(stats["total"]))
        self.pending_var.set(str(stats["pending"]))
        self.completed_var.set(str(stats["completed"]))
        pct = (stats["completed"] / stats["total"] * 100.0) if stats["total"] else 0.0
        self.progress_var.set(pct)
        self.progress_label.configure(text=f"{pct:.0f}% completed")


def run_cli() -> None:
    """Simple interactive command-line mode (--cli)."""
    manager = TaskManager()
    print("=== To-Do List Manager (CLI) ===")
    menu = (
        "\n1. List tasks\n"
        "2. Add task\n"
        "3. Update task\n"
        "4. Toggle complete\n"
        "5. Delete task\n"
        "6. Clear completed\n"
        "0. Exit\n"
    )
    while True:
        print(menu)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if choice == "1":
            tasks = manager.filter_tasks()
            if not tasks:
                print("No tasks yet.")
                continue
            for t in tasks:
                mark = "x" if t.get("completed") else " "
                due = f" | due {t['due_date']}" if t.get("due_date") else ""
                print(
                    f"  [{mark}] #{t['id']} {t['title']} "
                    f"({t['priority']}, {t['category']}{due})"
                )
            s = manager.stats()
            print(f"Total: {s['total']} | Pending: {s['pending']} | Done: {s['completed']}")
        elif choice == "2":
            title = input("Title: ").strip()
            priority = input("Priority [High/Medium/Low] (Medium): ").strip().title() or "Medium"
            category = input("Category (General): ").strip() or "General"
            due = input("Due date YYYY-MM-DD (optional): ").strip()
            try:
                task = manager.add_task(title, priority, category, due)
                print(f"Added task #{task['id']}.")
            except ValueError as exc:
                print(f"Error: {exc}")
        elif choice == "3":
            try:
                task_id = int(input("Task ID: ").strip())
                task = manager.get_task(task_id)
                if not task:
                    print("Task not found.")
                    continue
                title = input(f"Title ({task['title']}): ").strip() or task["title"]
                priority = (
                    input(f"Priority ({task['priority']}): ").strip().title()
                    or task["priority"]
                )
                category = (
                    input(f"Category ({task['category']}): ").strip() or task["category"]
                )
                due = input(f"Due ({task['due_date']}): ").strip() or task["due_date"]
                manager.update_task(task_id, title, priority, category, due)
                print("Task updated.")
            except (ValueError, KeyError) as exc:
                print(f"Error: {exc}")
        elif choice == "4":
            try:
                task_id = int(input("Task ID: ").strip())
                task = manager.toggle_task(task_id)
                print(f"Task #{task_id} completed={task['completed']}.")
            except (ValueError, KeyError) as exc:
                print(f"Error: {exc}")
        elif choice == "5":
            try:
                task_id = int(input("Task ID: ").strip())
                print("Deleted." if manager.delete_task(task_id) else "Task not found.")
            except ValueError:
                print("Invalid ID.")
        elif choice == "6":
            removed = manager.clear_completed()
            print(f"Cleared {removed} completed task(s).")
        else:
            print("Invalid option.")


def main() -> None:
    if "--cli" in sys.argv:
        run_cli()
        return
    root = tk.Tk()
    TodoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
