"""Build the beginner walkthrough notebook (no Jupyter install required to generate)."""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).parent / "notebooks" / "expense_analysis.ipynb"


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": _lines(text)}


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "metadata": {},
        "execution_count": None,
        "outputs": [],
        "source": _lines(text),
    }


def _lines(text: str) -> list[str]:
    text = text.strip("\n")
    if not text:
        return []
    parts = text.split("\n")
    return [p + "\n" for p in parts[:-1]] + [parts[-1]]


def main() -> None:
    cells = [
        md(
            """# Personal Expense Analysis (2025)

**Portfolio project** · Python · pandas · matplotlib · seaborn

This notebook is a full case study you can run cell by cell. It uses **demo data** (a slightly messy year of purchases), then answers:

1. Where did the money go?
2. How did spending change month to month?
3. Is eating out high compared with groceries?
4. Do weekends cost more than weekdays?

The same pipeline also lives in `analyze.py` if you want one script that saves the charts.

> Learning tip: run each cell with **Shift+Enter**. Read the markdown, then look at the output before moving on.
"""
        ),
        md(
            """## 0. Setup

pandas = tables (like Excel). matplotlib/seaborn = charts.
"""
        ),
        code(
            """from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", context="talk")
plt.rcParams["figure.figsize"] = (11, 6)

# Notebook lives in /notebooks, data lives in /data
DATA = Path("..") / "data" / "expenses.csv"
CHARTS = Path("..") / "outputs" / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

DATA"""
        ),
        md(
            """## 1. Load the CSV

`read_csv` turns a file into a **DataFrame** — a table with named columns.
"""
        ),
        code(
            """raw = pd.read_csv(DATA)
raw.head()"""
        ),
        md(
            """`info()` shows column types and missing values. `describe()` summarizes the numbers.
"""
        ),
        code(
            """raw.info()
print()
raw.describe(include="all")"""
        ),
        code(
            """print("Rows:", len(raw))
print("Missing values per column:")
raw.isna().sum()"""
        ),
        md(
            """## 2. Clean the data

Exports are rarely tidy. This file has:

- mixed dates (`2025-01-15` and `01/15/2025`)
- category aliases (`food`, `grocery`, `Dining`)
- a few missing amounts and merchants
- a few **negative** amounts (refunds)

The map below is a dictionary: messy name → clean name.
"""
        ),
        code(
            """CATEGORY_MAP = {
    "groceries": "Groceries",
    "grocery": "Groceries",
    "food": "Groceries",
    "dining": "Dining",
    "restaurants": "Dining",
    "eating out": "Dining",
    "transport": "Transport",
    "uber/lyft": "Transport",
    "travel": "Transport",
    "entertainment": "Entertainment",
    "fun": "Entertainment",
    "shopping": "Shopping",
    "amazon": "Shopping",
    "health": "Health",
    "medical": "Health",
    "utilities": "Utilities",
    "bills": "Utilities",
    "rent": "Rent",
    "housing": "Rent",
}

df = raw.copy()
df["date"] = pd.to_datetime(df["date"], format="mixed")
df["category"] = (
    df["category"].astype(str).str.strip().str.lower().map(CATEGORY_MAP)
)
df["merchant"] = df["merchant"].fillna("Unknown")
df["notes"] = df["notes"].fillna("")
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
df = df.dropna(subset=["amount", "category", "date"])
df = df.sort_values("date").reset_index(drop=True)
df.head()"""
        ),
        md(
            """## 3. Add columns that make analysis easier

`dt` is pandas' date toolkit. From one date you can get month, weekday, and weekend.
"""
        ),
        code(
            """df["month"] = df["date"].dt.to_period("M").astype(str)
df["month_name"] = df["date"].dt.strftime("%b")
df["month_num"] = df["date"].dt.month
df["weekday"] = df["date"].dt.day_name()
df["is_weekend"] = df["date"].dt.weekday >= 5

spend = df[df["amount"] > 0].copy()
refunds = df[df["amount"] < 0].copy()

print("Kept rows:", len(df))
print("Purchases:", len(spend), "| Refunds:", len(refunds))
spend[["date", "category", "merchant", "amount", "is_weekend"]].head()"""
        ),
        md(
            """## 4. Headline numbers

These are the figures you would put at the top of a report.
"""
        ),
        code(
            """total = spend["amount"].sum()
print(f"Total spend:       ${total:,.2f}")
print(f"Refunds:           ${refunds['amount'].sum():,.2f}")
print(f"Transactions:      {len(df)}")
print(f"Average purchase:  ${spend['amount'].mean():,.2f}")
print(f"Median purchase:   ${spend['amount'].median():,.2f}")
print(f"Date range:        {df['date'].min().date()} → {df['date'].max().date()}")"""
        ),
        md(
            """## 5. Spending by category

`groupby` is the most useful pandas skill for analysis: split the table, then sum / mean / count each group.
"""
        ),
        code(
            """by_category = (
    spend.groupby("category")["amount"]
    .agg(total="sum", transactions="count", average="mean")
    .sort_values("total", ascending=False)
)
by_category["share"] = by_category["total"] / by_category["total"].sum()
by_category"""
        ),
        md(
            """Rent usually dwarfs everything else. Looking **without rent** shows day-to-day habits.
"""
        ),
        code(
            """without_rent = spend[spend["category"] != "Rent"]
by_category_nr = (
    without_rent.groupby("category")["amount"].sum().sort_values(ascending=False)
)
by_category_nr.to_frame("total")"""
        ),
        md("## 6. Month by month"),
        code(
            """by_month = (
    spend.groupby(["month_num", "month_name"], as_index=False)["amount"]
    .sum()
    .sort_values("month_num")
)
by_month"""
        ),
        md("## 7. Charts"),
        code(
            """fig, ax = plt.subplots()
sns.lineplot(
    data=by_month, x="month_name", y="amount", marker="o", color="#2f6f4e", ax=ax
)
ax.set_title("Monthly spending in 2025")
ax.set_xlabel("")
ax.set_ylabel("USD")
fig.tight_layout()
fig.savefig(CHARTS / "monthly_spend.png", dpi=160)
plt.show()"""
        ),
        code(
            """fig, ax = plt.subplots()
plot_cat = by_category.reset_index()
sns.barplot(data=plot_cat, x="total", y="category", color="#2f6f4e", ax=ax)
ax.set_title("Spending by category")
ax.set_xlabel("USD")
ax.set_ylabel("")
fig.tight_layout()
fig.savefig(CHARTS / "spend_by_category.png", dpi=160)
plt.show()"""
        ),
        code(
            """fig, ax = plt.subplots()
plot_nr = by_category_nr.reset_index()
plot_nr.columns = ["category", "total"]
sns.barplot(data=plot_nr, x="total", y="category", color="#c45c26", ax=ax)
ax.set_title("Spending by category (excluding rent)")
ax.set_xlabel("USD")
ax.set_ylabel("")
fig.tight_layout()
fig.savefig(CHARTS / "spend_excluding_rent.png", dpi=160)
plt.show()"""
        ),
        code(
            """top_merchants = (
    spend.groupby("merchant")["amount"].sum().sort_values(ascending=False).head(8)
)
fig, ax = plt.subplots()
plot_m = top_merchants.reset_index()
plot_m.columns = ["merchant", "total"]
sns.barplot(data=plot_m, x="total", y="merchant", color="#3d5a80", ax=ax)
ax.set_title("Top merchants")
ax.set_xlabel("USD")
ax.set_ylabel("")
fig.tight_layout()
fig.savefig(CHARTS / "top_merchants.png", dpi=160)
plt.show()"""
        ),
        code(
            """weekend = (
    spend.groupby("is_weekend")["amount"]
    .sum()
    .rename(index={False: "Weekday", True: "Weekend"})
)
fig, ax = plt.subplots(figsize=(8, 6))
plot_w = weekend.reset_index()
plot_w.columns = ["when", "total"]
sns.barplot(data=plot_w, x="when", y="total", color="#b08968", ax=ax)
ax.set_title("Weekday vs weekend spending")
ax.set_xlabel("")
ax.set_ylabel("USD")
fig.tight_layout()
fig.savefig(CHARTS / "weekday_weekend.png", dpi=160)
plt.show()

print(f"Weekend share of spend: {weekend['Weekend'] / weekend.sum():.0%}")
print("(Weekends are about 29% of the days in a year.)")"""
        ),
        md(
            """## 8. Findings (write these on a resume or GitHub README)

After running the cells you should see numbers close to:

| Question | Result (demo data) |
|---|---|
| How much was spent in 2025? | **$38,184** across 614 kept transactions |
| What dominated the budget? | **Rent** at $17,400 (about 46%) |
| What was next, excluding rent? | **Groceries** $7,013 |
| Eating out vs cooking? | Dining was **0.71×** groceries — high, but not inverted |
| Seasonal pattern? | Peak **July** ($3,587), quietest **April** ($2,734) |
| Weekend effect? | **36%** of spend landed on weekends (more than 29% of days) |

**One decision this supports:** a small cap on weekend dining would move the weekend share closer to the share of days, without touching rent or utilities.

If you replace the CSV with your own expenses, rewrite this table from *your* outputs. That personal version is the one to screenshot for a portfolio.
"""
        ),
        md(
            """## 9. Your turn

Try these in new cells. Delete the `raise` line when you write an answer.
"""
        ),
        code(
            """# 1) Average grocery trip
# Hint: spend.loc[spend["category"] == "Groceries", "amount"].mean()

"""
        ),
        code(
            """# 2) Busiest weekday for dining
# Hint: spend[spend["category"] == "Dining"].groupby("weekday").size()

"""
        ),
        code(
            """# 3) Monthly spend excluding rent — line chart
# Hint: without_rent.groupby(["month_num", "month_name"], as_index=False)["amount"].sum()

"""
        ),
        md(
            """## 10. Use your own file

Save a CSV with columns `date, category, merchant, amount, payment_method, notes` and change the `DATA` path in the setup cell.

Your Tkinter expenses tracker (`expensestracker.py` in the repo root) already collects date, category, and amount. Next upgrade for that app: **Save as CSV** so this notebook can read it.
"""
        ),
    ]

    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "pygments_lexer": "ipython3"},
        },
        "cells": cells,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(nb, indent=1), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
