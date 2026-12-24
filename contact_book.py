"""Contact Book Application using Python and Tkinter.

Allows users to add, view, search, update, and delete contacts storing
name, phone number, email, and address with persistent JSON storage.
"""

from __future__ import annotations

import json
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Any

DATA_FILE = Path(__file__).with_name("contacts.json")


class ContactManager:
    """Handles contact storage and CRUD/search operations."""

    def __init__(self, data_file: Path = DATA_FILE) -> None:
        self.data_file = data_file
        self.contacts: list[dict[str, Any]] = []
        self.load()

    def load(self) -> None:
        """Load contacts from the JSON data file."""
        if not self.data_file.exists():
            self.contacts = []
            return
        try:
            content = json.loads(self.data_file.read_text(encoding="utf-8"))
            self.contacts = content if isinstance(content, list) else []
        except (OSError, json.JSONDecodeError):
            self.contacts = []

    def save(self) -> None:
        """Persist contacts to the JSON data file."""
        self.data_file.write_text(
            json.dumps(self.contacts, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def _next_id(self) -> int:
        if not self.contacts:
            return 1
        return max(int(c.get("id", 0)) for c in self.contacts) + 1

    def add_contact(
        self,
        name: str,
        phone: str,
        email: str = "",
        address: str = "",
    ) -> dict[str, Any]:
        """Create and save a new contact."""
        clean_name = name.strip()
        clean_phone = phone.strip()
        if not clean_name:
            raise ValueError("Contact name cannot be empty.")
        if not clean_phone:
            raise ValueError("Phone number cannot be empty.")

        contact: dict[str, Any] = {
            "id": self._next_id(),
            "name": clean_name,
            "phone": clean_phone,
            "email": email.strip(),
            "address": address.strip(),
        }
        self.contacts.append(contact)
        self.save()
        return contact

    def get_contact(self, contact_id: int) -> dict[str, Any] | None:
        """Return a contact by ID, or None if not found."""
        for contact in self.contacts:
            if int(contact.get("id", -1)) == contact_id:
                return contact
        return None

    def list_contacts(self) -> list[dict[str, Any]]:
        """Return all contacts sorted alphabetically by name."""
        return sorted(self.contacts, key=lambda c: str(c.get("name", "")).lower())

    def search_contacts(self, query: str) -> list[dict[str, Any]]:
        """Search contacts by name or phone number."""
        q = query.strip().lower()
        if not q:
            return self.list_contacts()
        q_digits = "".join(ch for ch in q if ch.isdigit())
        matches: list[dict[str, Any]] = []
        for contact in self.list_contacts():
            name = str(contact.get("name", "")).lower()
            phone = str(contact.get("phone", "")).lower()
            phone_digits = "".join(ch for ch in phone if ch.isdigit())
            if q in name or q in phone or (q_digits and q_digits in phone_digits):
                matches.append(contact)
        return matches

    def update_contact(
        self,
        contact_id: int,
        name: str,
        phone: str,
        email: str,
        address: str,
    ) -> dict[str, Any]:
        """Update an existing contact's details."""
        contact = self.get_contact(contact_id)
        if contact is None:
            raise KeyError(f"Contact #{contact_id} not found.")
        clean_name = name.strip()
        clean_phone = phone.strip()
        if not clean_name:
            raise ValueError("Contact name cannot be empty.")
        if not clean_phone:
            raise ValueError("Phone number cannot be empty.")

        contact["name"] = clean_name
        contact["phone"] = clean_phone
        contact["email"] = email.strip()
        contact["address"] = address.strip()
        self.save()
        return contact

    def delete_contact(self, contact_id: int) -> bool:
        """Delete a contact by ID. Returns True if removed."""
        before = len(self.contacts)
        self.contacts = [c for c in self.contacts if int(c.get("id", -1)) != contact_id]
        if len(self.contacts) != before:
            self.save()
            return True
        return False


class EditContactDialog(tk.Toplevel):
    """Modal dialog for editing an existing contact."""

    def __init__(self, parent: tk.Tk, contact: dict[str, Any], on_save: Any) -> None:
        super().__init__(parent)
        self.contact = contact
        self.on_save = on_save
        self.title(f"Edit Contact - {contact.get('name', '')}")
        self.resizable(False, False)
        self.configure(bg="#F8FAFC")
        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self._center_on_parent(parent)

    def _build_ui(self) -> None:
        frame = ttk.Frame(self, padding=18)
        frame.pack(fill=tk.BOTH, expand=True)

        self.name_var = tk.StringVar(value=str(self.contact.get("name", "")))
        self.phone_var = tk.StringVar(value=str(self.contact.get("phone", "")))
        self.email_var = tk.StringVar(value=str(self.contact.get("email", "")))
        self.address_var = tk.StringVar(value=str(self.contact.get("address", "")))

        fields = (
            ("Name *:", self.name_var),
            ("Phone *:", self.phone_var),
            ("Email:", self.email_var),
            ("Address:", self.address_var),
        )
        for row, (label, var) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=(0, 8))
            entry = ttk.Entry(frame, textvariable=var, width=42)
            entry.grid(row=row, column=1, sticky="ew", pady=(0, 8), padx=(10, 0))
            if row == 0:
                entry.focus_set()
                entry.select_range(0, tk.END)

        btn_row = ttk.Frame(frame)
        btn_row.grid(row=4, column=0, columnspan=2, sticky="e", pady=(6, 0))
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
        x = parent.winfo_rootx() + max((parent.winfo_width() - self.winfo_width()) // 2, 0)
        y = parent.winfo_rooty() + max((parent.winfo_height() - self.winfo_height()) // 2, 0)
        self.geometry(f"+{x}+{y}")

    def _handle_save(self) -> None:
        try:
            self.on_save(
                contact_id=int(self.contact["id"]),
                name=self.name_var.get(),
                phone=self.phone_var.get(),
                email=self.email_var.get(),
                address=self.address_var.get(),
            )
        except (ValueError, KeyError) as exc:
            messagebox.showerror("Invalid Input", str(exc), parent=self)
            return
        self.destroy()


class ContactBookApp:
    """Tkinter GUI for the Contact Book application."""

    def __init__(self, root: tk.Tk, manager: ContactManager | None = None) -> None:
        self.root = root
        self.manager = manager or ContactManager()

        self.root.title("Contact Book")
        self.root.geometry("920x620")
        self.root.minsize(760, 500)
        self.root.configure(bg="#F1F5F9")

        self._configure_styles()
        self._build_ui()
        self.refresh_contacts()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", font=("Segoe UI", 10), background="#F1F5F9", foreground="#0F172A")
        style.configure("Card.TFrame", background="#FFFFFF")
        style.configure("Header.TFrame", background="#0F172A")
        style.configure(
            "HeaderTitle.TLabel",
            background="#0F172A",
            foreground="#FFFFFF",
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "HeaderSub.TLabel",
            background="#0F172A",
            foreground="#CBD5E1",
            font=("Segoe UI", 10),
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

    def _build_ui(self) -> None:
        # Header
        header = ttk.Frame(self.root, style="Header.TFrame", padding=(24, 16))
        header.pack(fill=tk.X)

        left = ttk.Frame(header, style="Header.TFrame")
        left.pack(side=tk.LEFT)
        ttk.Label(left, text="Contact Book", style="HeaderTitle.TLabel").pack(anchor="w")
        ttk.Label(
            left,
            text="Store, search, update, and manage your contacts",
            style="HeaderSub.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        self.count_label = ttk.Label(header, text="0 contacts", style="HeaderSub.TLabel")
        self.count_label.pack(side=tk.RIGHT)

        container = ttk.Frame(self.root, padding=(20, 14))
        container.pack(fill=tk.BOTH, expand=True)

        # Add contact card
        add_card = tk.Frame(
            container, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1
        )
        add_card.pack(fill=tk.X, pady=(0, 12))
        add_inner = ttk.Frame(add_card, style="Card.TFrame", padding=14)
        add_inner.pack(fill=tk.X)

        ttk.Label(add_inner, text="Add New Contact", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 8)
        )

        self.new_name_var = tk.StringVar()
        self.new_phone_var = tk.StringVar()
        self.new_email_var = tk.StringVar()
        self.new_address_var = tk.StringVar()

        ttk.Label(add_inner, text="Name *", background="#FFFFFF").grid(
            row=1, column=0, sticky="w"
        )
        ttk.Label(add_inner, text="Phone *", background="#FFFFFF").grid(
            row=1, column=1, sticky="w", padx=(10, 0)
        )
        ttk.Label(add_inner, text="Email", background="#FFFFFF").grid(
            row=1, column=2, sticky="w", padx=(10, 0)
        )
        ttk.Label(add_inner, text="Address", background="#FFFFFF").grid(
            row=1, column=3, sticky="w", padx=(10, 0)
        )

        name_entry = ttk.Entry(add_inner, textvariable=self.new_name_var)
        name_entry.grid(row=2, column=0, sticky="ew", pady=(3, 0))
        phone_entry = ttk.Entry(add_inner, textvariable=self.new_phone_var)
        phone_entry.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=(3, 0))
        email_entry = ttk.Entry(add_inner, textvariable=self.new_email_var)
        email_entry.grid(row=2, column=2, sticky="ew", padx=(10, 0), pady=(3, 0))
        address_entry = ttk.Entry(add_inner, textvariable=self.new_address_var)
        address_entry.grid(row=2, column=3, sticky="ew", padx=(10, 0), pady=(3, 0))

        for entry in (name_entry, phone_entry, email_entry, address_entry):
            entry.bind("<Return>", lambda _e: self.add_contact())

        for col in range(4):
            add_inner.columnconfigure(col, weight=1)

        ttk.Button(
            add_inner,
            text="+ Add Contact",
            style="Accent.TButton",
            command=self.add_contact,
        ).grid(row=2, column=4, padx=(12, 0), pady=(3, 0))

        # Search bar
        search_bar = ttk.Frame(container)
        search_bar.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(search_bar, text="Search (name or phone):").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_args: self.refresh_contacts())
        ttk.Entry(search_bar, textvariable=self.search_var, width=36).pack(
            side=tk.LEFT, padx=(8, 8)
        )
        ttk.Button(search_bar, text="Clear", command=lambda: self.search_var.set("")).pack(
            side=tk.LEFT
        )

        # Contacts table
        table_frame = tk.Frame(
            container, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1
        )
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        columns = ("name", "phone", "email", "address")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("name", text="Name")
        self.tree.heading("phone", text="Phone Number")
        self.tree.heading("email", text="Email")
        self.tree.heading("address", text="Address")

        self.tree.column("name", width=190, anchor="w")
        self.tree.column("phone", width=150, anchor="w")
        self.tree.column("email", width=220, anchor="w")
        self.tree.column("address", width=260, anchor="w")

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", lambda _e: self.edit_selected_contact())
        self.tree.bind("<Delete>", lambda _e: self.delete_selected_contact())

        # Action bar
        action_bar = ttk.Frame(container)
        action_bar.pack(fill=tk.X)

        ttk.Button(
            action_bar,
            text="View Details",
            command=self.view_selected_contact,
        ).pack(side=tk.LEFT)
        ttk.Button(
            action_bar,
            text="Edit Contact",
            style="Accent.TButton",
            command=self.edit_selected_contact,
        ).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(
            action_bar,
            text="Delete Contact",
            style="Danger.TButton",
            command=self.delete_selected_contact,
        ).pack(side=tk.LEFT, padx=(8, 0))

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

    def _selected_contact_id(self) -> int | None:
        sel = self.tree.selection()
        if not sel:
            return None
        try:
            return int(sel[0])
        except ValueError:
            return None

    def add_contact(self) -> None:
        try:
            contact = self.manager.add_contact(
                name=self.new_name_var.get(),
                phone=self.new_phone_var.get(),
                email=self.new_email_var.get(),
                address=self.new_address_var.get(),
            )
        except ValueError as exc:
            messagebox.showwarning("Cannot Add Contact", str(exc), parent=self.root)
            return

        self.new_name_var.set("")
        self.new_phone_var.set("")
        self.new_email_var.set("")
        self.new_address_var.set("")
        self.refresh_contacts()
        self.status_bar_var.set(f"Added contact: {contact['name']}")

    def view_selected_contact(self) -> None:
        contact_id = self._selected_contact_id()
        if contact_id is None:
            messagebox.showinfo(
                "No Selection", "Please select a contact first.", parent=self.root
            )
            return
        contact = self.manager.get_contact(contact_id)
        if contact is None:
            return
        details = (
            f"Name    : {contact.get('name', '')}\n"
            f"Phone   : {contact.get('phone', '')}\n"
            f"Email   : {contact.get('email', '') or '-'}\n"
            f"Address : {contact.get('address', '') or '-'}"
        )
        messagebox.showinfo(f"Contact Details - {contact['name']}", details, parent=self.root)

    def edit_selected_contact(self) -> None:
        contact_id = self._selected_contact_id()
        if contact_id is None:
            messagebox.showinfo(
                "No Selection", "Please select a contact to edit.", parent=self.root
            )
            return
        contact = self.manager.get_contact(contact_id)
        if contact is None:
            return

        def _apply_update(**kwargs: Any) -> None:
            updated = self.manager.update_contact(**kwargs)
            self.refresh_contacts()
            self.status_bar_var.set(f"Updated contact: {updated['name']}")

        EditContactDialog(self.root, contact, _apply_update)

    def delete_selected_contact(self) -> None:
        contact_id = self._selected_contact_id()
        if contact_id is None:
            messagebox.showinfo(
                "No Selection", "Please select a contact to delete.", parent=self.root
            )
            return
        contact = self.manager.get_contact(contact_id)
        if contact is None:
            return
        confirmed = messagebox.askyesno(
            "Delete Contact",
            f"Are you sure you want to delete:\n\n{contact['name']} ({contact['phone']})?",
            parent=self.root,
        )
        if not confirmed:
            return
        self.manager.delete_contact(contact_id)
        self.refresh_contacts()
        self.status_bar_var.set(f"Deleted contact: {contact['name']}")

    def refresh_contacts(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        contacts = self.manager.search_contacts(self.search_var.get())
        for contact in contacts:
            self.tree.insert(
                "",
                tk.END,
                iid=str(contact["id"]),
                values=(
                    contact.get("name", ""),
                    contact.get("phone", ""),
                    contact.get("email", "") or "-",
                    contact.get("address", "") or "-",
                ),
            )

        total = len(self.manager.contacts)
        self.count_label.configure(
            text=f"{total} contact{'s' if total != 1 else ''}"
        )


def run_cli() -> None:
    """Simple interactive command-line mode (--cli)."""
    manager = ContactManager()
    print("=== Contact Book (CLI) ===")
    menu = (
        "\n1. View contact list\n"
        "2. Add contact\n"
        "3. Search contact\n"
        "4. Update contact\n"
        "5. Delete contact\n"
        "0. Exit\n"
    )
    while True:
        print(menu)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if choice == "1":
            contacts = manager.list_contacts()
            if not contacts:
                print("No contacts saved yet.")
                continue
            for c in contacts:
                print(f"  #{c['id']}  {c['name']}  -  {c['phone']}")
        elif choice == "2":
            name = input("Name: ").strip()
            phone = input("Phone: ").strip()
            email = input("Email (optional): ").strip()
            address = input("Address (optional): ").strip()
            try:
                contact = manager.add_contact(name, phone, email, address)
                print(f"Added contact #{contact['id']}: {contact['name']}.")
            except ValueError as exc:
                print(f"Error: {exc}")
        elif choice == "3":
            query = input("Search name or phone: ").strip()
            results = manager.search_contacts(query)
            if not results:
                print("No matching contacts found.")
                continue
            for c in results:
                print(
                    f"  #{c['id']}  {c['name']} | {c['phone']} | "
                    f"{c['email'] or '-'} | {c['address'] or '-'}"
                )
        elif choice == "4":
            try:
                contact_id = int(input("Contact ID: ").strip())
                contact = manager.get_contact(contact_id)
                if not contact:
                    print("Contact not found.")
                    continue
                name = input(f"Name ({contact['name']}): ").strip() or contact["name"]
                phone = input(f"Phone ({contact['phone']}): ").strip() or contact["phone"]
                email = input(f"Email ({contact['email']}): ").strip() or contact["email"]
                address = (
                    input(f"Address ({contact['address']}): ").strip() or contact["address"]
                )
                manager.update_contact(contact_id, name, phone, email, address)
                print("Contact updated.")
            except (ValueError, KeyError) as exc:
                print(f"Error: {exc}")
        elif choice == "5":
            try:
                contact_id = int(input("Contact ID: ").strip())
                print("Deleted." if manager.delete_contact(contact_id) else "Contact not found.")
            except ValueError:
                print("Invalid ID.")
        else:
            print("Invalid option.")


def main() -> None:
    if "--cli" in sys.argv:
        run_cli()
        return
    root = tk.Tk()
    ContactBookApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
