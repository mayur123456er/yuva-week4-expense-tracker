"""
Yuva Internship — Week 4: Mini Project — Expense Tracker

Features:
1. Add an expense (date, category, amount).
2. View all saved expenses.
3. View total spending by category.
4. View a monthly summary: total, highest-spending category,
   and average spending per calendar day.
5. Save records in expenses.csv so they remain available next time.

The first run creates expenses.csv with 15 clearly labelled sample records
for November 2026. Later runs load the existing CSV and do not add them again.
"""

import csv
import os
from datetime import datetime
from collections import defaultdict

CSV_FILE = "expenses.csv"

# These 15 records make the project easy to demonstrate and test.
# Replace or add to them with your own sample expenses if preferred.
SAMPLE_EXPENSES = [
    ["2026-11-01", "Food", "250.00"],
    ["2026-11-02", "Transport", "80.00"],
    ["2026-11-03", "Groceries", "620.00"],
    ["2026-11-04", "Food", "180.00"],
    ["2026-11-05", "Bills", "950.00"],
    ["2026-11-06", "Transport", "120.00"],
    ["2026-11-08", "Food", "300.00"],
    ["2026-11-10", "Shopping", "750.00"],
    ["2026-11-12", "Groceries", "430.00"],
    ["2026-11-14", "Food", "220.00"],
    ["2026-11-16", "Transport", "90.00"],
    ["2026-11-18", "Bills", "600.00"],
    ["2026-11-20", "Food", "275.00"],
    ["2026-11-24", "Shopping", "500.00"],
    ["2026-11-28", "Groceries", "350.00"],
]


def initialise_file():
    """Create the CSV with a header and 15 sample records on first run only."""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["date", "category", "amount"])
            writer.writerows(SAMPLE_EXPENSES)
        print(f"Created {CSV_FILE} with 15 sample expenses for November 2026.")


def load_expenses():
    """Read saved expenses from CSV and return them as a list of dictionaries."""
    expenses = []
    if not os.path.exists(CSV_FILE):
        initialise_file()

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                # Ignore malformed rows rather than stopping the whole app.
                datetime.strptime(row["date"], "%Y-%m-%d")
                amount = float(row["amount"])
                if row["category"].strip() and amount > 0:
                    expenses.append({
                        "date": row["date"],
                        "category": row["category"].strip(),
                        "amount": amount
                    })
            except (ValueError, KeyError):
                print(f"Skipped an invalid CSV row: {row}")
    return expenses


def save_expenses(expenses):
    """Write all expense records to the CSV file, replacing its old contents."""
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        fieldnames = ["date", "category", "amount"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for expense in expenses:
            writer.writerow({
                "date": expense["date"],
                "category": expense["category"],
                "amount": f'{expense["amount"]:.2f}'
            })


def get_valid_date():
    """Ask for a date in YYYY-MM-DD format and validate that it exists."""
    while True:
        entered_date = input("Enter date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(entered_date, "%Y-%m-%d")
            return entered_date
        except ValueError:
            print("Invalid date. Example of a valid date: 2026-11-25.")


def get_valid_amount():
    """Ask for a positive numeric amount."""
    while True:
        try:
            amount = float(input("Enter amount (INR): "))
            if amount > 0:
                return amount
            print("Amount must be greater than zero.")
        except ValueError:
            print("Please enter a number, for example 125.50.")


def add_expense(expenses):
    """Collect one expense, append it to the list, and save it to CSV."""
    print("\n--- Add an Expense ---")
    expense_date = get_valid_date()
    category = input("Enter category (e.g., Food, Travel, Bills): ").strip()
    while not category:
        print("Category cannot be blank.")
        category = input("Enter category: ").strip()

    amount = get_valid_amount()
    expenses.append({
        "date": expense_date,
        "category": category.title(),
        "amount": amount
    })
    save_expenses(expenses)
    print("Expense added and saved successfully.")


def view_all_expenses(expenses):
    """Display every expense in date order."""
    print("\n--- All Expenses ---")
    if not expenses:
        print("No expenses have been recorded.")
        return

    print(f'{"Date":<14} {"Category":<18} {"Amount (INR)":>14}')
    print("-" * 48)
    for item in sorted(expenses, key=lambda x: x["date"]):
        print(f'{item["date"]:<14} {item["category"]:<18} {item["amount"]:>14.2f}')
    print("-" * 48)
    print(f"Number of records: {len(expenses)}")


def category_summary(expenses):
    """Calculate and display total spending for each category."""
    print("\n--- Spending by Category ---")
    if not expenses:
        print("No expenses available to summarise.")
        return

    totals = defaultdict(float)
    for item in expenses:
        totals[item["category"]] += item["amount"]

    for category in sorted(totals):
        print(f"{category:<18} INR {totals[category]:.2f}")


def monthly_summary(expenses):
    """Summarise a chosen month using YYYY-MM and calendar-day average."""
    print("\n--- Monthly Summary ---")
    while True:
        month = input("Enter month (YYYY-MM), e.g., 2026-11: ").strip()
        try:
            month_date = datetime.strptime(month, "%Y-%m")
            break
        except ValueError:
            print("Invalid month. Please use YYYY-MM, for example 2026-11.")

    monthly_items = [item for item in expenses if item["date"].startswith(month)]
    if not monthly_items:
        print(f"No expenses found for {month}.")
        return

    total = sum(item["amount"] for item in monthly_items)
    category_totals = defaultdict(float)
    for item in monthly_items:
        category_totals[item["category"]] += item["amount"]

    highest_amount = max(category_totals.values())
    highest_categories = [
        category for category, amount in category_totals.items()
        if amount == highest_amount
    ]

    # The daily average uses all calendar days in the selected month,
    # including days on which no expense was recorded.
    if month_date.month == 12:
        next_month = datetime(month_date.year + 1, 1, 1)
    else:
        next_month = datetime(month_date.year, month_date.month + 1, 1)
    first_day = datetime(month_date.year, month_date.month, 1)
    days_in_month = (next_month - first_day).days
    average_per_day = total / days_in_month

    print(f"\nSummary for {month}")
    print(f"Number of expenses: {len(monthly_items)}")
    print(f"Total spent: INR {total:.2f}")
    print(
        "Highest spending category: "
        + ", ".join(highest_categories)
        + f" (INR {highest_amount:.2f})"
    )
    print(
        f"Average per calendar day: INR {average_per_day:.2f} "
        f"({total:.2f} / {days_in_month} days)"
    )


def main():
    """Run the expense tracker menu until the user chooses Exit."""
    initialise_file()
    expenses = load_expenses()

    while True:
        print("\n========== EXPENSE TRACKER ==========")
        print("1. Add an expense")
        print("2. View all expenses")
        print("3. View total spent per category")
        print("4. View monthly summary")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            view_all_expenses(expenses)
        elif choice == "3":
            category_summary(expenses)
        elif choice == "4":
            monthly_summary(expenses)
        elif choice == "5":
            print(f"Your expenses are saved in {CSV_FILE}. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
