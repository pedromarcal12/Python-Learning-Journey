# 2025 Expense Analysis

A beginner-friendly **pandas** project you can put on a portfolio. It takes a messy year of sample purchases, cleans them, and answers a few money questions with tables and charts.

This is **demo data**, not a real bank export. The questions and the workflow are the same ones you would use on your own CSV later.

## What it shows

- Load a CSV and inspect it (`head`, `info`, missing values)
- Clean messy categories, mixed dates, blanks, and refunds
- Summarize spending with `groupby`
- Plot monthly trend, categories, merchants, and weekday vs weekend
- Write a short findings list a recruiter can skim

## Headline findings (demo data)

| Question | Result |
|---|---|
| How much was spent in 2025? | **$38,184** across 614 kept rows |
| What dominated the budget? | **Rent** $17,400 (~46%) |
| Next, excluding rent? | **Groceries** $7,013 |
| Dining vs groceries? | Dining was **0.71×** grocery spend |
| Seasonal pattern? | Peak **July** ($3,587), quietest **April** ($2,734) |
| Weekend effect? | **36%** of spend on weekends (weekends are ~29% of days) |

These numbers come from `python analyze.py`. If you change the CSV, update this table.

## Tools

Python · pandas · NumPy · matplotlib · seaborn · Jupyter

## How to run

From this folder in PowerShell:

```powershell
python -m pip install -r requirements.txt
python generate_data.py
python analyze.py
jupyter notebook notebooks/expense_analysis.ipynb
```

`analyze.py` writes charts to `outputs/charts/` and a cleaned CSV to `outputs/expenses_clean.csv`. The notebook walks through the same steps with explanations and practice cells.

## Swap in your own data

Export or type expenses with these columns:

| date | category | merchant | amount | payment_method | notes |
|------|----------|----------|--------|----------------|-------|

Then point the notebook at your file instead of `data/expenses.csv`.

## Project structure

```
expense-analysis/
  data/expenses.csv          sample (slightly messy) input
  notebooks/expense_analysis.ipynb
  analyze.py                 reproducible chart pipeline
  generate_data.py           rebuilds the sample CSV
  outputs/charts/            portfolio images
```
