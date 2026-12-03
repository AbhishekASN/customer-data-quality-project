# Customer Data Quality Analysis & Dashboard

Cleaning and reconciling a messy, multi-source retail dataset (customer, order,
and returns feeds) using Python and SQL, then preparing a trusted output for a
Power BI dashboard.

## Scenario

A retail business receives three separate weekly exports — a **customer** feed
from the CRM, an **orders** feed from the sales system, and a **returns** feed
from logistics. Because the feeds are pulled independently, they carry the
usual real-world problems: inconsistent formatting, duplicate records, missing
values, and records that don't reconcile across systems.

This project profiles the raw exports, quantifies the data quality issues,
cleans and reconciles the three sources, and produces a single trusted dataset
ready for BI reporting.

Dataset: derived from the public Superstore retail dataset (~10,000 order
lines), split into three source files and deliberately re-messified to mirror
a realistic multi-source export. See `make_messy_sources.py` for exactly how
each issue was introduced.

## What's in this repo

```
data/raw/                    the three "as received" messy source exports
notebooks/data_quality_pipeline.ipynb   full analysis, cleaning, and reconciliation
sql/reconciliation_queries.sql          standalone SQL used to reconcile the sources
output/                      cleaned dataset + scorecard + charts, ready for Power BI
make_messy_sources.py        generates the messy source files (setup only, not analysis)
```

## Results

| Data quality check | Before | After |
|---|---|---|
| Duplicate customer records | 24 | 0 |
| Duplicate order lines | 251 | 0 |
| Sales values stored as currency text | 2,557 | 0 |
| Mixed Order Date formats | 3 formats | 1 (ISO 8601) |
| Negative Quantity values | 210 | corrected & flagged |
| Orphan return records (no matching order) | 15 | 15 (flagged — genuine upstream issue) |

Full numbers, method, and code are in the notebook. The orphan return records
are intentionally left as "flagged" rather than "fixed" — they represent a
real referential break between two source systems that cleaning can't resolve
on its own, and reporting that honestly is part of the analysis.

## Tools

Python (Pandas, NumPy), SQL (SQLite), Matplotlib, Power BI

## Building the Power BI dashboard

1. Open Power BI Desktop and import `output/cleaned_superstore.xlsx`.
2. Build three visuals:
   - **Data quality scorecard** — a table or card visual using `output/dq_scorecard.csv` showing before/after counts per check.
   - **Sales by Region** — a bar chart on the cleaned `Sales` field grouped by `Region`.
   - **Flagged records table** — a filtered table showing rows where `negative_qty_flag`, `profit_missing_flag`, or `missing_customer_flag` is true, for follow-up review.
3. Add a page-level filter on `was_returned` to let a viewer isolate returned orders.

## How to reproduce

```bash
pip install pandas numpy jupyter matplotlib openpyxl
python make_messy_sources.py                 # regenerate the raw source files
jupyter nbconvert --to notebook --execute --inplace notebooks/data_quality_pipeline.ipynb
```

---
*Note: `make_messy_sources.py` exists only to simulate realistic source-system
messiness for this portfolio project — a genuine multi-source pipeline would
skip that step and start directly from the raw exports.*
