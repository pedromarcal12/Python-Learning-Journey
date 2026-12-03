"""Create a realistic sample expenses CSV for the analysis notebook.

The file is intentionally a little messy (typos, missing values, mixed
category names) so the cleaning step in the notebook has something real
to do. Treat this as demo data, not a personal finance export.
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

RANDOM_SEED = 42
YEAR = 2025
OUTPUT = Path(__file__).parent / "data" / "expenses.csv"

RENT = 1450.00
CATEGORIES = {
    "Rent": [("Landlord", 1450.00, 1)],
    "Groceries": [
        ("Aldi", (35, 95), 0.45),
        ("Trader Joe's", (28, 80), 0.25),
        ("Whole Foods", (40, 120), 0.20),
        ("Corner Market", (8, 25), 0.10),
    ],
    "Dining": [
        ("Cafe Luna", (8, 22), 0.30),
        ("Noodle House", (12, 28), 0.25),
        ("Pizza Place", (14, 32), 0.20),
        ("Taco Truck", (9, 16), 0.15),
        ("Date Night Bistro", (45, 90), 0.10),
    ],
    "Transport": [
        ("Metro Card", (12, 32), 0.40),
        ("Uber", (9, 28), 0.35),
        ("Gas Station", (28, 55), 0.15),
        ("Bike Share", (4, 12), 0.10),
    ],
    "Utilities": [
        ("Electric Co", (70, 140), 1.0),
        ("Internet", (65, 65), 1.0),
        ("Phone", (40, 40), 1.0),
    ],
    "Entertainment": [
        ("Cinema", (12, 28), 0.25),
        ("Spotify", (11.99, 11.99), 0.15),
        ("Concert", (35, 85), 0.15),
        ("Bowling", (18, 40), 0.15),
        ("Bookshop", (12, 30), 0.30),
    ],
    "Health": [
        ("Pharmacy", (8, 35), 0.50),
        ("Gym", (35, 35), 0.30),
        ("Clinic Copay", (25, 60), 0.20),
    ],
    "Shopping": [
        ("Target", (18, 75), 0.40),
        ("Amazon", (12, 65), 0.40),
        ("Clothing Store", (25, 90), 0.20),
    ],
}

# What a beginner export often looks like before cleaning
CATEGORY_ALIASES = {
    "Groceries": ["Groceries", "grocery", "Food", "food"],
    "Dining": ["Dining", "restaurants", "Eating out", "dining"],
    "Transport": ["Transport", "transport", "Uber/Lyft", "travel"],
    "Entertainment": ["Entertainment", "fun", "Entertainment "],
    "Shopping": ["Shopping", "shopping", "Amazon"],
    "Health": ["Health", "health", "medical"],
    "Utilities": ["Utilities", "bills", "Utilities"],
    "Rent": ["Rent", "rent", "Housing"],
}

PAYMENT_METHODS = ["Debit", "Credit", "Cash", "Debit", "Credit"]
NOTES = {
    "Groceries": ["weekly shop", "snacks", "meal prep", ""],
    "Dining": ["lunch", "dinner with friends", "takeout", "coffee"],
    "Transport": ["commute", "weekend trip", ""],
    "Entertainment": ["subscription", "night out", ""],
    "Health": ["refill", "checkup", ""],
    "Shopping": ["household", "gift", ""],
    "Utilities": ["monthly bill", ""],
    "Rent": ["monthly rent", ""],
}


def _amount(bounds: tuple[float, float] | float) -> float:
    if isinstance(bounds, tuple):
        low, high = bounds
        if low == high:
            return round(float(low), 2)
        return round(random.uniform(low, high), 2)
    return round(float(bounds), 2)


def build_rows() -> list[dict]:
    random.seed(RANDOM_SEED)
    rows: list[dict] = []
    start = date(YEAR, 1, 1)
    end = date(YEAR, 12, 31)
    day = start

    while day <= end:
        # Rent on the 1st
        if day.day == 1:
            rows.append(_row(day, "Rent", "Landlord", RENT, "Debit", "monthly rent"))

        # Utilities around the 5th
        if day.day == 5:
            rows.append(_row(day, "Utilities", "Electric Co", _amount((70, 140)), "Debit", "monthly bill"))
            rows.append(_row(day, "Utilities", "Internet", 65.00, "Credit", "monthly bill"))
            rows.append(_row(day, "Utilities", "Phone", 40.00, "Debit", "monthly bill"))

        # Gym on the 3rd
        if day.day == 3:
            rows.append(_row(day, "Health", "Gym", 35.00, "Credit", "membership"))

        # Spotify on the 12th
        if day.day == 12:
            rows.append(_row(day, "Entertainment", "Spotify", 11.99, "Credit", "subscription"))

        weekday = day.weekday()  # 0 = Monday
        if weekday < 5:
            if random.random() < 0.55:
                rows.append(_random_from(day, "Dining"))
            if random.random() < 0.40:
                rows.append(_random_from(day, "Transport"))
            if random.random() < 0.12:
                rows.append(_random_from(day, "Health"))
        else:
            if random.random() < 0.70:
                rows.append(_random_from(day, "Dining"))
            if random.random() < 0.35:
                rows.append(_random_from(day, "Entertainment"))
            if random.random() < 0.30:
                rows.append(_random_from(day, "Shopping"))
            if random.random() < 0.25:
                rows.append(_random_from(day, "Transport"))

        # Groceries a few times a week
        if weekday in (0, 3, 6) and random.random() < 0.75:
            rows.append(_random_from(day, "Groceries"))

        day += timedelta(days=1)

    # A handful of messy rows so cleaning is visible in the notebook
    messy_index = random.sample(range(len(rows)), 12)
    for i in messy_index[:4]:
        rows[i]["amount"] = None  # missing amount
    for i in messy_index[4:7]:
        rows[i]["amount"] = -abs(float(rows[i]["amount"]))  # refund
    for i in messy_index[7:10]:
        rows[i]["category"] = rows[i]["category"] + " "  # trailing space
    for i in messy_index[10:]:
        rows[i]["merchant"] = None

    return rows


def _random_from(day: date, category: str) -> dict:
    merchants = CATEGORIES[category]
    if category in {"Rent"}:
        merchant, amount, _ = merchants[0]
        return _row(day, category, merchant, amount, "Debit", "monthly rent")

    names, bounds_list, weights = zip(
        *[(m[0], m[1], m[2]) for m in merchants]
    )
    merchant = random.choices(names, weights=weights, k=1)[0]
    bounds = next(b for n, b, _ in merchants if n == merchant)
    amount = _amount(bounds)
    note = random.choice(NOTES[category])
    method = random.choice(PAYMENT_METHODS)
    return _row(day, category, merchant, amount, method, note)


def _row(day: date, category: str, merchant: str, amount: float | None, method: str, note: str) -> dict:
    alias = random.choice(CATEGORY_ALIASES[category])
    # Mix a few date formats the way exports often do
    if random.random() < 0.12:
        date_value = day.strftime("%m/%d/%Y")
    else:
        date_value = day.isoformat()
    return {
        "date": date_value,
        "category": alias,
        "merchant": merchant,
        "amount": amount,
        "payment_method": method,
        "notes": note,
    }


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    rows = build_rows()
    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT, index=False)
    print(f"Wrote {len(df)} rows to {OUTPUT}")


if __name__ == "__main__":
    main()
