"""
Generates three messy 'source system' exports from the clean public Superstore
dataset, to simulate the kind of multi-source data a Data Analyst actually
receives (inconsistent casing, mixed date formats, duplicates, orphan keys,
currency-as-text, missing values). This script is scaffolding only — it is
NOT part of the analysis notebook itself. The notebook works only with the
files this script produces, exactly as an analyst would receive them.
"""
import pandas as pd
import numpy as np
import random

random.seed(42)
np.random.seed(42)

df = pd.read_csv("/home/claude/resume/superstore_raw.csv", encoding="utf-8-sig")

# ---------------------------------------------------------------
# 1) CUSTOMERS source (dimension-style export from a CRM system)
# ---------------------------------------------------------------
customers = (
    df[["Customer ID", "Customer Name", "Segment", "Country", "City", "State", "Region"]]
    .drop_duplicates(subset=["Customer ID"])
    .reset_index(drop=True)
)

# Inconsistent country naming
country_variants = {"United States": ["United States", "USA", "US", "united states"]}
customers["Country"] = customers["Country"].apply(
    lambda c: random.choice(country_variants.get(c, [c]))
)

# Inconsistent casing / stray whitespace on city and state
def messy_case(x):
    r = random.random()
    if r < 0.15:
        return f"  {x.upper()}  "
    elif r < 0.3:
        return x.lower()
    return x

customers["City"] = customers["City"].apply(messy_case)
customers["State"] = customers["State"].apply(messy_case)

# Introduce ~4% missing State values
mask = np.random.rand(len(customers)) < 0.04
customers.loc[mask, "State"] = np.nan

# Duplicate ~3% of customer rows (slightly re-cased, as if re-exported twice)
dupe_rows = customers.sample(frac=0.03, random_state=1).copy()
dupe_rows["City"] = dupe_rows["City"].astype(str).str.upper()
customers = pd.concat([customers, dupe_rows], ignore_index=True).sample(frac=1, random_state=2).reset_index(drop=True)

customers.to_csv("/home/claude/dq_project/data/raw/customers_source.csv", index=False)

# ---------------------------------------------------------------
# 2) ORDERS source (transactional export from the sales system)
# ---------------------------------------------------------------
orders = df[[
    "Row ID", "Order ID", "Customer ID", "Order Date", "Ship Date", "Ship Mode",
    "Product ID", "Category", "Sub-Category", "Product Name",
    "Sales", "Quantity", "Discount", "Profit"
]].copy()

# Mixed date formats across rows (as if pulled from different regional exports)
def mix_date_format(d):
    dt = pd.to_datetime(d)
    fmt = random.choice(["%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y"])
    return dt.strftime(fmt)

orders["Order Date"] = orders["Order Date"].apply(mix_date_format)
orders["Ship Date"] = orders["Ship Date"].apply(mix_date_format)

# Ship Mode inconsistent casing
orders["Ship Mode"] = orders["Ship Mode"].apply(messy_case)

# Sales stored as currency text with commas/$ for a chunk of rows
def messyfy_currency(v):
    if random.random() < 0.25:
        return f"${v:,.2f}"
    return v

orders["Sales"] = orders["Sales"].apply(messyfy_currency)

# ~2% of Quantity values corrupted to negative (data entry errors)
neg_mask = np.random.rand(len(orders)) < 0.02
orders.loc[neg_mask, "Quantity"] = -orders.loc[neg_mask, "Quantity"]

# ~3% missing Profit values
prof_mask = np.random.rand(len(orders)) < 0.03
orders.loc[prof_mask, "Profit"] = np.nan

# Duplicate ~2.5% of order lines (double-extracted rows)
dupe_orders = orders.sample(frac=0.025, random_state=3)
orders = pd.concat([orders, dupe_orders], ignore_index=True).sample(frac=1, random_state=4).reset_index(drop=True)

orders.to_csv("/home/claude/dq_project/data/raw/orders_source.csv", index=False)

# ---------------------------------------------------------------
# 3) RETURNS source (small export from the returns/logistics system)
# ---------------------------------------------------------------
returned_orders = df["Order ID"].drop_duplicates().sample(frac=0.06, random_state=5).tolist()
# add some orphan Order IDs that don't exist in the orders source at all
orphan_ids = [f"US-2019-{100000+i}" for i in range(15)]
returns = pd.DataFrame({
    "Order ID": returned_orders + orphan_ids,
    "Return Reason": np.random.choice(
        ["Wrong item", "Damaged", "No longer needed", "Not as described", ""],
        size=len(returned_orders) + len(orphan_ids)
    ),
})
# duplicate a few return rows
returns = pd.concat([returns, returns.sample(frac=0.05, random_state=6)], ignore_index=True)
returns.to_csv("/home/claude/dq_project/data/raw/returns_source.csv", index=False)

print("customers_source.csv:", customers.shape)
print("orders_source.csv:", orders.shape)
print("returns_source.csv:", returns.shape)
