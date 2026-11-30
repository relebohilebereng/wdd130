import csv
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox


EXPENSES_FILE = "expenses.csv"
CATEGORIES = ["Food", "Transport", "Utilities", "Entertainment", "Housing", "Other"]


def validate_amount(amount_text):
    """Check that the entered expense amount is a positive number
    and return it as a float. Raises ValueError if invalid.
    """
    try:
        amount = float(amount_text)
    except (ValueError, TypeError):
        raise ValueError("Amount must be a valid number.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    return round(amount, 2)


def save_expense(filename, date_str, category, description, amount):
    """Append a validated expense record to the CSV file."""
    file_exists = os.path.exists(filename) and os.path.getsize(filename) > 0

    with open(filename, "at", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if not file_exists:
            writer.writerow(["Date", "Category", "Description", "Amount"])
        writer.writerow([date_str, category, description.strip(), f"{amount:.2f}"])


def load_expenses(filename):
    """Read expense rows from the CSV file and return a list of dictionaries."""
    expenses = []
    if not os.path.exists(filename):
        return expenses

    with open(filename, "rt", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            if row and row.get("Amount"):
                expenses.append({
                    "date": row["Date"],
                    "category": row["Category"],
                    "description": row["Description"],
                    "amount": float(row["Amount"]),
                })
    return expenses


def calculate_total_spent(expenses):
    """Take a list of expense dictionaries and return the total amount spent."""
    total = sum(item["amount"] for item in expenses)
    return round(total, 2)


def calculate_category_totals(expenses):
    """Group expenses by category and return a dictionary mapping
    each category to its total cost.
    """
    totals = {}
    for item in expenses:
        cat = item["category"]
        totals[cat] = round(totals.get(cat, 0.0) + item["amount"], 2)
    return totals


def calculate_remaining_budget(monthly_budget, total_spent):
    """Subtract total spending from the monthly budget and return
    the remaining balance.
    """
    return round(monthly_budget - total_spent, 2)


def build_gui(root):
    """Create and arrange the labels, entry fields, dropdowns,
    and buttons in the tkinter window.
    """
    root.title("Personal Expense & Monthly Budget Analyzer")
    root.geometry("680x540")
    root.resizable(False, False)

    main_frame = ttk.Frame(root, padding=15)
    main_frame.pack(fill=tk.BOTH, expand=True)

    # --- Budget Section ---
    budget_frame = ttk.LabelFrame(main_frame, text="Monthly Budget", padding=10)
    budget_frame.pack(fill=tk.X, pady=(0, 10))

    ttk.Label(budget_frame, text="Monthly Budget ($):").grid(row=0, column=0, padx=5, sticky="w")
    budget_var = tk.StringVar(value="1000.00")
    budget_entry = ttk.Entry(budget_frame, textvariable=budget_var, width=15)
    budget_entry.grid(row=0, column=1, padx=5)

    # --- Add Expense Section ---
    input_frame = ttk.LabelFrame(main_frame, text="Log New Expense", padding=10)
    input_frame.pack(fill=tk.X, pady=(0, 10))

    ttk.Label(input_frame, text="Category:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
    category_var = tk.StringVar(value=CATEGORIES)
    category_combo = ttk.Combobox(
        input_frame, textvariable=category_var, values=CATEGORIES, state="readonly", width=16
    )
    category_combo.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(input_frame, text="Description:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
    desc_var = tk.StringVar()
    desc_entry = ttk.Entry(input_frame, textvariable=desc_var, width=22)
    desc_entry.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(input_frame, text="Amount ($):").grid(row=1, column=0, padx=5, pady=5, sticky="w")
    amount_var = tk.StringVar()
    amount_entry = ttk.Entry(input_frame, textvariable=amount_var, width=18)
    amount_entry.grid(row=1, column=1, padx=5, pady=5)

    # --- Expense History Table ---
    table_frame = ttk.LabelFrame(main_frame, text="Recorded Expenses", padding=10)
    table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

    columns = ("Date", "Category", "Description", "Amount")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
    for col in columns:
        tree.heading(col, text=col)
    tree.column("Date", width=110, anchor="center")
    tree.column("Category", width=120, anchor="center")
    tree.column("Description", width=270, anchor="w")
    tree.column("Amount", width=100, anchor="e")
    tree.pack(fill=tk.BOTH, expand=True)

    # --- Summary Section ---
    summary_frame = ttk.LabelFrame(main_frame, text="Budget Summary", padding=10)
    summary_frame.pack(fill=tk.X)

    total_label = ttk.Label(summary_frame, text="Total Spent: $0.00", font=("Segoe UI", 10, "bold"))
    total_label.grid(row=0, column=0, padx=10, sticky="w")

    remaining_label = ttk.Label(
        summary_frame, text="Remaining Budget: $1000.00", font=("Segoe UI", 10, "bold")
    )
    remaining_label.grid(row=0, column=1, padx=10, sticky="w")

    category_label = ttk.Label(summary_frame, text="By Category: None", wraplength=620)
    category_label.grid(row=1, column=0, columnspan=2, padx=10, pady=(6, 0), sticky="w")

    def refresh_display():
        """Reload expenses from CSV and update table and summary labels."""
        for item in tree.get_children():
            tree.delete(item)

        expenses = load_expenses(EXPENSES_FILE)
        for exp in expenses:
            tree.insert(
                "",
                tk.END,
                values=(exp["date"], exp["category"], exp["description"], f"${exp['amount']:.2f}"),
            )

        total_spent = calculate_total_spent(expenses)
        cat_totals = calculate_category_totals(expenses)

        try:
            monthly_budget = validate_amount(budget_var.get())
        except ValueError:
            monthly_budget = 0.0

        remaining = calculate_remaining_budget(monthly_budget, total_spent)

        total_label.config(text=f"Total Spent: ${total_spent:.2f}")
        remaining_label.config(
            text=f"Remaining Budget: ${remaining:.2f}",
            foreground="red" if remaining < 0 else "green",
        )

        if cat_totals:
            breakdown = " | ".join(f"{cat}: ${amt:.2f}" for cat, amt in cat_totals.items())
            category_label.config(text=f"By Category: {breakdown}")
        else:
            category_label.config(text="By Category: None")

    def handle_add_expense():
        """Validate user inputs, save the new expense, and refresh the GUI."""
        description = desc_var.get().strip()
        if not description:
            messagebox.showwarning("Missing Description", "Please enter an expense description.")
            return

        try:
            amount = validate_amount(amount_var.get())
        except ValueError as err:
            messagebox.showerror("Invalid Amount", str(err))
            return

        today_str = datetime.now().strftime("%Y-%m-%d")
        save_expense(EXPENSES_FILE, today_str, category_var.get(), description, amount)

        desc_var.set("")
        amount_var.set("")
        refresh_display()

    add_btn = ttk.Button(input_frame, text="Add Expense", command=handle_add_expense)
    add_btn.grid(row=1, column=3, padx=5, pady=5, sticky="e")

    update_budget_btn = ttk.Button(budget_frame, text="Update Summary", command=refresh_display)
    update_budget_btn.grid(row=0, column=2, padx=5)

    refresh_display()


def main():
    """Initialize the main tkinter window and launch the application."""
    root = tk.Tk()
    build_gui(root)
    root.mainloop()


if _name_ == "_main_":
    main()