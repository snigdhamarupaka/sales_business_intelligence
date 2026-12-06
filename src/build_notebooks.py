"""Create the three checked-in, executable Jupyter analysis notebooks."""

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]


def notebook(cells, name):
    nb = nbf.v4.new_notebook()
    nb["cells"] = [
        nbf.v4.new_markdown_cell(source) if kind == "md" else nbf.v4.new_code_cell(source)
        for kind, source in cells
    ]
    nb["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3"},
    }
    nbf.validate(nb)
    nbf.write(nb, ROOT / "python" / name)


setup = """from pathlib import Path
import sys
ROOT = Path.cwd()
if not (ROOT / "src").exists():
    ROOT = Path.cwd().parent
sys.path.insert(0, str(ROOT))
from src.analysis import load_sources, prepare_fact, summarize
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
sns.set_theme(style="whitegrid")
tables = load_sources()
"""

notebook([
    ("md", "# Data Cleaning & Validation\n\nAll source records are deterministically generated and synthetic. This notebook checks source quality, fixes data types, joins dimensions with cardinality validation, engineers sales features, and writes the shared Power BI/Tableau analysis fact. It fails loudly on invalid keys rather than silently dropping records."),
    ("code", setup),
    ("md", "## Source completeness and duplicates\n\nMissing values and duplicate keys are measured before transformation. The generated inputs are expected to be clean; any new defect is treated as an exception during the validated transformation."),
    ("code", """quality = pd.DataFrame([
    {"table": name, "rows": len(frame), "missing_cells": int(frame.isna().sum().sum()),
     "duplicate_rows": int(frame.duplicated().sum())}
    for name, frame in tables.items()
])
display(quality)
assert tables["orders"]["order_id"].is_unique
assert tables["order_details"]["order_detail_id"].is_unique
"""),
    ("md", "## Type correction, integrity and feature engineering\n\n`order_date` is parsed as a date; numeric columns retain numeric types. Net revenue applies line discounts, profit subtracts unit cost, and realized sales include Completed orders only. Cancellations and returns remain available as operational statuses."),
    ("code", """fact = prepare_fact(tables)
fact[["order_date", "quantity", "unit_price", "unit_cost", "discount_pct",
      "net_revenue", "profit", "profit_margin", "order_month", "status"]].dtypes
"""),
    ("code", """# IQR fence is a diagnostic only: high-value transactions are not removed automatically.
q1, q3 = fact["net_revenue"].quantile([.25, .75])
upper_fence = q3 + 1.5 * (q3 - q1)
outliers = fact.loc[fact["net_revenue"] > upper_fence]
print(f"Upper IQR fence: ${upper_fence:,.2f}; high-value line count: {len(outliers):,}")
print("These records are retained pending business validation.")
"""),
    ("code", """out = ROOT / "dataset" / "processed"
out.mkdir(parents=True, exist_ok=True)
fact.to_csv(out / "sales_fact.csv", index=False, date_format="%Y-%m-%d")
print(f"Validated {len(fact):,} lines. No join row loss: {len(fact) == len(tables['order_details'])}.")
"""),
], "data_cleaning.ipynb")

notebook([
    ("md", "# Exploratory Data Analysis\n\nAnalyze realized sales at order-line grain. Visualizations and summaries exclude Returned and Cancelled orders from revenue and profit while preserving those statuses for operations monitoring."),
    ("code", setup),
    ("code", """fact = prepare_fact(tables)
sales = fact.loc[fact["is_realized"]].copy()
summary = summarize(fact, tables)
pd.Series({k: summary[k] for k in ["revenue", "profit", "profit_margin",
                                    "average_order_value", "completed_orders"]})
"""),
    ("md", "## Revenue and profit distributions\n\nTransaction amounts are typically right-skewed. The box plot reports outliers without removing them; a valid large order remains part of realized performance."),
    ("code", """fig, axes = plt.subplots(1, 2, figsize=(12, 4))
sns.histplot(sales["net_revenue"], bins=40, ax=axes[0], color="#2463eb")
axes[0].set(title="Net revenue per order line", xlabel="USD")
sns.histplot(sales["profit"], bins=40, ax=axes[1], color="#159d78")
axes[1].set(title="Profit per order line", xlabel="USD")
plt.tight_layout()
"""),
    ("md", "## Monthly and regional trends\n\nThe date line is monthly realized revenue. Regional bars use profit, not revenue alone, to emphasize value creation."),
    ("code", """monthly = sales.groupby("order_month")["net_revenue"].sum()
fig, axes = plt.subplots(1, 2, figsize=(14, 4))
monthly.plot(ax=axes[0], color="#2463eb")
axes[0].set(title="Monthly realized revenue", xlabel="Month", ylabel="USD")
region = sales.groupby("region_name")["profit"].sum().sort_values()
region.plot.barh(ax=axes[1], color="#159d78")
axes[1].set(title="Profit by region", xlabel="USD")
plt.tight_layout()
"""),
    ("md", "## Customer purchasing patterns and discount margin\n\nCustomer order counts separate one-time from repeat buyers. Discount margin is profit divided by revenue for each band (a weighted margin), not an average of line-level ratios."),
    ("code", """customer_orders = sales.groupby("customer_id")["order_id"].nunique()
print(f"Customers with 2+ completed orders: {customer_orders.ge(2).sum():,} / {len(tables['customers']):,}")
display(sales.groupby("discount_band", observed=False).agg(
    revenue=("net_revenue", "sum"), profit=("profit", "sum"), lines=("order_detail_id", "count")
).assign(weighted_margin=lambda x: x.profit / x.revenue))
"""),
    ("md", "## Correlation and category comparison\n\nCorrelation is descriptive, not causal. Price, quantity, discount and order value may move together because of product mix."),
    ("code", """numeric = sales[["quantity", "unit_price", "discount_pct", "net_revenue", "profit"]]
display(numeric.corr(numeric_only=True).round(2))
sns.heatmap(numeric.corr(numeric_only=True), annot=True, cmap="vlag", center=0)
plt.title("Order-line feature correlation")
plt.tight_layout()
"""),
    ("code", """display(sales.groupby("category_name").agg(
    revenue=("net_revenue", "sum"), profit=("profit", "sum")
).assign(margin=lambda x: x.profit / x.revenue).sort_values("revenue", ascending=False))
"""),
], "exploratory_data_analysis.ipynb")

notebook([
    ("md", "# Business Insights & Recommendations\n\nEvery metric below is calculated directly from the included generated source data. The dataset is fictional; findings demonstrate a reproducible analysis workflow, not claims about a real market."),
    ("code", setup),
    ("code", """fact = prepare_fact(tables)
insights = summarize(fact, tables)
"""),
    ("md", "## KPI scorecard"),
    ("code", """pd.Series({
    "Realized revenue (USD)": insights["revenue"],
    "Realized profit (USD)": insights["profit"],
    "Profit margin": insights["profit_margin"],
    "Completed orders": insights["completed_orders"],
    "Average order value (USD)": insights["average_order_value"],
    "Repeat-customer rate": insights["repeat_customer_rate"],
    "Peak month": insights["monthly_peak"]["month"],
})
"""),
    ("md", "## Evidence: category, region and segment"),
    ("code", """display(pd.DataFrame(insights["category"]).sort_values("revenue", ascending=False))
display(pd.DataFrame(insights["region"]).sort_values("profit", ascending=False))
display(pd.DataFrame(insights["segment"]).sort_values("revenue", ascending=False))
"""),
    ("md", "## Discount analysis and declining products"),
    ("code", """display(pd.DataFrame(insights["discount_bands"]))
display(pd.DataFrame(insights["declining_products"]).sort_values("yoy_growth"))
"""),
    ("md", "## Recommended actions\n\n- Protect availability for the largest revenue category while tracking its profit and margin.\n- Direct regional experiments based on incremental profit, not revenue ranking alone.\n- Test repeat-customer retention campaigns with a holdout group and monitor contribution margin.\n- Investigate declining product lines for stockouts, returns, substitutions and pricing before discontinuation.\n- Apply margin floors to discounts; use controlled experiments to validate incremental lift.\n- Plan inventory around observed high-sales months, then validate seasonality on the complete trend.\n\nThe companion `reports/business_insights.md` writes the exact calculated values, evidence tables and assumptions when the analysis pipeline runs."),
], "business_insights.ipynb")

print("Created three validated notebooks in", ROOT / "python")
