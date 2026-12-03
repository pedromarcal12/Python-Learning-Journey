"""Clean the sample expenses file and save portfolio charts + a summary.

Run from this folder:

    python analyze.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

DATA_PATH = Path(__file__).parent / "data" / "expenses.csv"
OUTPUT_DIR = Path(__file__).parent / "outputs"
CHART_DIR = OUTPUT_DIR / "charts"

CATEGORY_MAP = {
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


def load_and_clean(path: Path = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)

    df["date"] = pd.to_datetime(df["date"], format="mixed")
    df["category"] = (
        df["category"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(CATEGORY_MAP)
    )
    df["merchant"] = df["merchant"].fillna("Unknown")
    df["notes"] = df["notes"].fillna("")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # Keep refunds as negative, drop rows with no amount or no category
    df = df.dropna(subset=["amount", "category", "date"])

    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["month_name"] = df["date"].dt.strftime("%b")
    df["month_num"] = df["date"].dt.month
    df["weekday"] = df["date"].dt.day_name()
    df["is_weekend"] = df["date"].dt.weekday >= 5
    df["abs_amount"] = df["amount"].abs()
    return df.sort_values("date").reset_index(drop=True)


def summarize(df: pd.DataFrame) -> dict:
    spend = df[df["amount"] > 0]
    refunds = df[df["amount"] < 0]
    by_category = spend.groupby("category")["amount"].sum().sort_values(ascending=False)
    by_month = spend.groupby("month")["amount"].sum()
    by_merchant = spend.groupby("merchant")["amount"].sum().sort_values(ascending=False)
    dining = float(by_category.get("Dining", 0))
    groceries = float(by_category.get("Groceries", 0))
    without_rent = spend[spend["category"] != "Rent"]
    by_category_no_rent = (
        without_rent.groupby("category")["amount"].sum().sort_values(ascending=False)
    )

    return {
        "transactions": int(len(df)),
        "total_spend": float(spend["amount"].sum()),
        "total_refunds": float(refunds["amount"].sum()),
        "avg_transaction": float(spend["amount"].mean()),
        "top_category": by_category.index[0],
        "top_category_amount": float(by_category.iloc[0]),
        "quietest_month": by_month.idxmin(),
        "quietest_month_amount": float(by_month.min()),
        "busiest_month": by_month.idxmax(),
        "busiest_month_amount": float(by_month.max()),
        "top_merchant": by_merchant.index[0],
        "top_merchant_amount": float(by_merchant.iloc[0]),
        "dining_vs_groceries": dining / groceries if groceries else None,
        "weekend_share": float(
            spend.loc[spend["is_weekend"], "amount"].sum() / spend["amount"].sum()
        ),
        "discretionary": float(without_rent["amount"].sum()),
        "top_discretionary": by_category_no_rent.index[0],
        "top_discretionary_amount": float(by_category_no_rent.iloc[0]),
        "by_category": by_category,
        "by_category_no_rent": by_category_no_rent,
        "by_month": by_month,
        "by_merchant": by_merchant,
        "spend": spend,
        "without_rent": without_rent,
    }


def _style() -> None:
    sns.set_theme(style="whitegrid", context="talk")
    plt.rcParams.update(
        {
            "figure.facecolor": "#f6f1e7",
            "axes.facecolor": "#fbf7f0",
            "axes.edgecolor": "#2c3a2c",
            "axes.labelcolor": "#2c3a2c",
            "text.color": "#2c3a2c",
            "xtick.color": "#2c3a2c",
            "ytick.color": "#2c3a2c",
            "grid.color": "#d9d0c3",
            "font.family": "DejaVu Sans",
        }
    )


def save_charts(df: pd.DataFrame, summary: dict) -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    _style()
    palette = ["#2f6f4e", "#c45c26", "#3d5a80", "#b08968", "#6b3f69", "#7a9e7e", "#d4a373", "#4a5759"]
    spend = summary["spend"]

    fig, ax = plt.subplots(figsize=(11, 6))
    monthly = (
        spend.groupby(["month_num", "month_name"], as_index=False)["amount"]
        .sum()
        .sort_values("month_num")
    )
    sns.lineplot(data=monthly, x="month_name", y="amount", marker="o", color="#2f6f4e", ax=ax, linewidth=2.5)
    ax.set_title("Monthly spending in 2025")
    ax.set_xlabel("")
    ax.set_ylabel("USD")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "monthly_spend.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 6))
    cat = summary["by_category"].reset_index()
    cat.columns = ["category", "amount"]
    sns.barplot(
        data=cat,
        x="amount",
        y="category",
        hue="category",
        palette=palette[: len(cat)],
        dodge=False,
        legend=False,
        ax=ax,
    )
    ax.set_title("Spending by category")
    ax.set_xlabel("USD")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "spend_by_category.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 6))
    top = summary["by_merchant"].head(8).reset_index()
    top.columns = ["merchant", "amount"]
    sns.barplot(data=top, x="amount", y="merchant", color="#c45c26", ax=ax)
    ax.set_title("Top merchants")
    ax.set_xlabel("USD")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "top_merchants.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 6))
    weekend = (
        spend.groupby("is_weekend")["amount"]
        .sum()
        .rename(index={False: "Weekday", True: "Weekend"})
        .reset_index()
    )
    weekend.columns = ["when", "amount"]
    sns.barplot(data=weekend, x="when", y="amount", hue="when", palette=["#3d5a80", "#c45c26"], dodge=False, legend=False, ax=ax)
    ax.set_title("Weekday vs weekend spending")
    ax.set_xlabel("")
    ax.set_ylabel("USD")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "weekday_weekend.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 6))
    cat_nr = summary["by_category_no_rent"].reset_index()
    cat_nr.columns = ["category", "amount"]
    sns.barplot(
        data=cat_nr,
        x="amount",
        y="category",
        hue="category",
        palette=palette[: len(cat_nr)],
        dodge=False,
        legend=False,
        ax=ax,
    )
    ax.set_title("Spending by category (excluding rent)")
    ax.set_xlabel("USD")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "spend_excluding_rent.png", dpi=160)
    plt.close(fig)


def print_report(summary: dict) -> None:
    print("Expense analysis - 2025 demo data")
    print("-" * 40)
    print(f"Transactions kept: {summary['transactions']}")
    print(f"Total spend:      ${summary['total_spend']:,.2f}")
    print(f"Refunds:          ${summary['total_refunds']:,.2f}")
    print(f"Average purchase: ${summary['avg_transaction']:,.2f}")
    print(
        f"Largest category: {summary['top_category']} "
        f"(${summary['top_category_amount']:,.2f})"
    )
    print(
        f"Highest month:    {summary['busiest_month']} "
        f"(${summary['busiest_month_amount']:,.2f})"
    )
    print(
        f"Lowest month:     {summary['quietest_month']} "
        f"(${summary['quietest_month_amount']:,.2f})"
    )
    print(
        f"Top merchant:     {summary['top_merchant']} "
        f"(${summary['top_merchant_amount']:,.2f})"
    )
    print(
        f"Excluding rent:   ${summary['discretionary']:,.2f} "
        f"(top: {summary['top_discretionary']} "
        f"${summary['top_discretionary_amount']:,.2f})"
    )
    if summary["dining_vs_groceries"] is not None:
        print(f"Dining / groceries ratio: {summary['dining_vs_groceries']:.2f}")
    print(f"Weekend share of spend: {summary['weekend_share']:.0%}")
    print(f"Charts saved in {CHART_DIR}")


def main() -> None:
    df = load_and_clean()
    summary = summarize(df)
    save_charts(df, summary)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_DIR / "expenses_clean.csv", index=False)
    print_report(summary)


if __name__ == "__main__":
    main()
