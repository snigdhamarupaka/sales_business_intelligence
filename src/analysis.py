"""Clean synthetic source tables and calculate reproducible portfolio KPIs."""

from __future__ import annotations

import calendar
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset" / "raw"
PROCESSED = ROOT / "dataset" / "processed"
REPORT = ROOT / "reports" / "business_insights.md"
CHARTS = ROOT / "reports" / "charts"


def load_sources() -> dict[str, pd.DataFrame]:
    tables = ["regions", "categories", "customers", "products", "orders", "order_details"]
    return {name: pd.read_csv(RAW / f"{name}.csv") for name in tables}


def prepare_fact(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    orders, details = t["orders"].copy(), t["order_details"].copy()
    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    if orders["order_date"].isna().any():
        raise ValueError("Invalid or missing order_date values found.")
    if orders["order_id"].duplicated().any() or details["order_detail_id"].duplicated().any():
        raise ValueError("Duplicate primary keys found in raw orders/order_details.")
    if details[["quantity", "unit_price", "unit_cost", "discount_pct"]].isna().any().any():
        raise ValueError("Missing numeric order detail fields found.")
    if (details["quantity"] <= 0).any() or not details["discount_pct"].between(0, 1, inclusive="both").all():
        raise ValueError("Invalid quantity or discount outside [0, 1].")
    if not set(details["order_id"]).issubset(set(orders["order_id"])):
        raise ValueError("Order details reference unknown order IDs.")
    if not set(details["product_id"]).issubset(set(t["products"]["product_id"])):
        raise ValueError("Order details reference unknown product IDs.")

    products = t["products"].rename(columns={
        "unit_price": "catalog_unit_price", "unit_cost": "catalog_unit_cost"
    })
    fact = (details.merge(orders, on="order_id", how="inner", validate="many_to_one")
            .merge(products, on="product_id", how="inner", validate="many_to_one")
            .merge(t["categories"], on="category_id", how="inner", validate="many_to_one")
            .merge(t["customers"], on="customer_id", how="inner", validate="many_to_one", suffixes=("", "_customer"))
            .merge(t["regions"], on="region_id", how="inner", validate="many_to_one"))
    if len(fact) != len(details):
        raise ValueError("Join dropped rows; investigate source key integrity.")
    fact["gross_revenue"] = fact["quantity"] * fact["unit_price"]
    fact["net_revenue"] = fact["gross_revenue"] * (1 - fact["discount_pct"])
    fact["profit"] = fact["quantity"] * (fact["unit_price"] * (1 - fact["discount_pct"]) - fact["unit_cost"])
    fact["profit_margin"] = np.where(fact["net_revenue"] != 0, fact["profit"] / fact["net_revenue"], np.nan)
    fact["order_month"] = fact["order_date"].dt.to_period("M").astype(str)
    fact["order_year"] = fact["order_date"].dt.year
    fact["discount_band"] = pd.cut(fact["discount_pct"], [0, .05, .15, .25, 1.001],
                                   labels=["0-4.9%", "5-14.9%", "15-24.9%", "25%+"],
                                   right=False, include_lowest=True)
    fact["is_realized"] = fact["status"].eq("Completed")
    fact["realized_revenue"] = fact["net_revenue"].where(fact["is_realized"], 0)
    fact["realized_profit"] = fact["profit"].where(fact["is_realized"], 0)
    return fact


def summarize(fact: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> dict:
    sold = fact[fact["is_realized"]].copy()
    revenue = sold["net_revenue"].sum()
    profit = sold["profit"].sum()
    order_revenue = sold.groupby("order_id")["net_revenue"].sum()
    customer_rev = sold.groupby(["customer_id", "customer_name", "segment"], as_index=False)["net_revenue"].sum()
    customer_orders = sold.groupby("customer_id")["order_id"].nunique()
    segments = (sold.groupby("segment").agg(revenue=("net_revenue", "sum"), profit=("profit", "sum"),
                                             orders=("order_id", "nunique"))
                .sort_values("revenue", ascending=False))
    segments["revenue_share"] = segments["revenue"] / revenue
    categories = (sold.groupby("category_name").agg(revenue=("net_revenue", "sum"), profit=("profit", "sum"))
                  .sort_values("revenue", ascending=False))
    categories["margin"] = categories["profit"] / categories["revenue"]
    regions = (sold.groupby("region_name").agg(revenue=("net_revenue", "sum"), profit=("profit", "sum"))
               .sort_values("profit", ascending=False))
    regions["margin"] = regions["profit"] / regions["revenue"]
    monthly = sold.groupby("order_month")["net_revenue"].sum().sort_index()
    month_of_year = (sold.assign(month_number=sold["order_date"].dt.month)
                     .groupby("month_number")["net_revenue"].sum().sort_values(ascending=False))
    yearly_product = sold.groupby(["product_id", "product_name", "order_year"])["net_revenue"].sum().unstack(fill_value=0)
    year_comparison = yearly_product.reindex(columns=[2024, 2025], fill_value=0)
    year_comparison["yoy_growth"] = np.where(year_comparison[2024] > 0,
                                               year_comparison[2025] / year_comparison[2024] - 1, np.nan)
    discount = sold.groupby("discount_band", observed=False).agg(
        revenue=("net_revenue", "sum"), profit=("profit", "sum"), line_count=("order_detail_id", "count"))
    discount["margin"] = discount["profit"] / discount["revenue"]
    status_counts = tables["orders"]["status"].value_counts(normalize=True)
    repeat_rate = customer_orders.ge(2).sum() / len(tables["customers"])
    return {
        "row_counts": {name: len(frame) for name, frame in tables.items()},
        "completed_orders": int(sold["order_id"].nunique()),
        "returned_orders": int((tables["orders"]["status"] == "Returned").sum()),
        "cancelled_orders": int((tables["orders"]["status"] == "Cancelled").sum()),
        "revenue": float(revenue), "profit": float(profit),
        "profit_margin": float(profit / revenue), "average_order_value": float(order_revenue.mean()),
        "repeat_customer_rate": float(repeat_rate),
        "category": categories.reset_index().to_dict("records"),
        "region": regions.reset_index().to_dict("records"),
        "segment": segments.reset_index().to_dict("records"),
        "monthly_peak": {"month": str(monthly.idxmax()), "revenue": float(monthly.max())},
        "monthly_low": {"month": str(monthly.idxmin()), "revenue": float(monthly.min())},
        "top_calendar_months": [
            {"month": calendar.month_name[int(month)], "revenue": float(value)}
            for month, value in month_of_year.head(3).items()
        ],
        "declining_products": year_comparison.sort_values("yoy_growth").head(5).reset_index().to_dict("records"),
        "discount_bands": discount.reset_index().to_dict("records"),
        "status_share": {key: float(value) for key, value in status_counts.items()},
        "data_quality": {
            "duplicate_order_keys": int(tables["orders"]["order_id"].duplicated().sum()),
            "duplicate_detail_keys": int(tables["order_details"]["order_detail_id"].duplicated().sum()),
            "missing_values": int(sum(frame.isna().sum().sum() for frame in tables.values())),
        },
        "top_customers": customer_rev.sort_values("net_revenue", ascending=False).head(10).to_dict("records"),
    }


def write_report(summary: dict) -> None:
    currency = lambda x: f"${x:,.2f}"
    category_rows = "\n".join(f"| {r['category_name']} | {currency(r['revenue'])} | {currency(r['profit'])} | {r['margin']:.1%} |"
                              for r in summary["category"])
    region_rows = "\n".join(f"| {r['region_name']} | {currency(r['revenue'])} | {currency(r['profit'])} | {r['margin']:.1%} |"
                            for r in summary["region"])
    segment_rows = "\n".join(f"| {r['segment']} | {currency(r['revenue'])} | {r['revenue_share']:.1%} |"
                             for r in summary["segment"])
    discount_rows = "\n".join(f"| {r['discount_band']} | {currency(r['revenue'])} | {currency(r['profit'])} | {r['margin']:.1%} |"
                              for r in summary["discount_bands"])
    decline_rows = "\n".join(f"| {r['product_name']} | {currency(r.get(2024, 0))} | {currency(r.get(2025, 0))} | {r['yoy_growth']:.1%} |"
                             for r in summary["declining_products"] if pd.notna(r["yoy_growth"]))
    seasonality_rows = "\n".join(f"| {r['month']} | {currency(r['revenue'])} |"
                                 for r in summary["top_calendar_months"])
    text = f"""# Northstar Retail | Business Insights

> Evidence generated from the included deterministic synthetic dataset. Sales KPIs include **Completed** orders only; Returned and Cancelled orders are tracked separately and excluded from realized revenue/profit. Monetary values are USD.

## Executive scorecard

| KPI | Result |
|---|---:|
| Realized revenue | {currency(summary['revenue'])} |
| Realized profit | {currency(summary['profit'])} |
| Profit margin | {summary['profit_margin']:.1%} |
| Completed orders | {summary['completed_orders']:,} |
| Average order value | {currency(summary['average_order_value'])} |
| Repeat-customer rate | {summary['repeat_customer_rate']:.1%} |
| Returned / cancelled orders | {summary['returned_orders']:,} / {summary['cancelled_orders']:,} |

## Findings

### Category mix
| Category | Revenue | Profit | Margin |
|---|---:|---:|---:|
{category_rows}

The leading category by revenue is **{summary['category'][0]['category_name']}** at {currency(summary['category'][0]['revenue'])}; prioritize in-stock availability and cross-sell complementary items. Protect margin as well as sales: category margins differ, so use profit and margin as companion measures.

### Regional profitability
| Region | Revenue | Profit | Margin |
|---|---:|---:|---:|
{region_rows}

**{summary['region'][0]['region_name']}** ranks first for profit at {currency(summary['region'][0]['profit'])}. Compare its margin ({summary['region'][0]['margin']:.1%}) with other regions before reallocating spend; higher scale alone does not establish better unit economics.

### Customer segments
| Segment | Revenue | Revenue share |
|---|---:|---:|
{segment_rows}

The largest revenue segment is **{summary['segment'][0]['segment']}** ({summary['segment'][0]['revenue_share']:.1%} of realized sales). Build retention and replenishment campaigns for this group while monitoring contribution margin.

### Seasonality and product decline
The highest-revenue month in the observed period is **{summary['monthly_peak']['month']}** ({currency(summary['monthly_peak']['revenue'])}); the lowest is **{summary['monthly_low']['month']}** ({currency(summary['monthly_low']['revenue'])}). Use this five-year history to plan inventory and promotional calendars, but validate recurring seasonality against a full monthly series.

Summing completed sales across all five years gives these strongest calendar months:

| Calendar month | Five-year revenue |
|---|---:|
{seasonality_rows}

The five weakest 2025-versus-2024 product revenue changes are:

| Product | 2024 revenue | 2025 revenue | YoY |
|---|---:|---:|---:|
{decline_rows}

Treat declining products as a review queue, not proof of causal demand loss; investigate stockouts, assortment changes and return rates before discontinuing.

### Discounts and margin
| Discount band | Revenue | Profit | Margin |
|---|---:|---:|---:|
{discount_rows}

Higher discount bands must be evaluated using weighted profit margin. Set approval thresholds or targeted eligibility for discounts that compress margin, and test alternatives with a controlled experiment before rollout.

## Recommended actions
1. **Protect category availability:** use the leading revenue category as a replenishment priority; monitor its profit margin and stockouts weekly.
2. **Target regional investment by profit:** start with the profit-leading region, then compare incremental margin and acquisition costs before shifting budget.
3. **Retain repeat buyers:** measure cohorts and customer lifetime value; test replenishment and cross-sell offers with a holdout group.
4. **Review declining SKUs:** investigate the listed products for stockouts, price changes, returns, and substitution before deciding on exit or recovery promotions.
5. **Govern markdowns:** require a margin floor and report net profit after discount; test discount alternatives against control groups.
6. **Plan for peaks:** align inventory and campaign staffing to the peak month, with a pre-season forecast and post-event margin review.

## Data caveats
- Entirely synthetic data, generated with a fixed seed; it is not evidence about a real retailer or market.
- 2025 is a full calendar year in the generated period (through December 31).
- Revenue is line quantity × unit price × (1 − discount); profit subtracts unit cost and has no overhead allocation.
- Returns and cancellations are order statuses, not line-level refunds; excluded from realized sales KPIs.
- AOV is realized revenue divided by distinct completed orders.
- Discount bands are mutually exclusive line-level groups; weighted margin uses summed profit divided by summed net revenue.
"""
    REPORT.write_text(text, encoding="utf-8")


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)
    tables = load_sources()
    fact = prepare_fact(tables)
    for name, frame in tables.items():
        frame.to_csv(PROCESSED / f"{name}.csv", index=False)
    fact.to_csv(PROCESSED / "sales_fact.csv", index=False, date_format="%Y-%m-%d")
    summary = summarize(fact, tables)
    (PROCESSED / "kpi_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    write_report(summary)

    sold = fact[fact["is_realized"]]
    sns.set_theme(style="whitegrid", palette="deep")
    monthly = sold.groupby("order_month")["net_revenue"].sum()
    plt.figure(figsize=(12, 4))
    monthly.plot(color="#2463eb", linewidth=1.5)
    plt.title("Monthly realized revenue")
    plt.ylabel("Revenue (USD)")
    plt.tight_layout()
    plt.savefig(CHARTS / "monthly_revenue.png", dpi=150)
    plt.close()
    plt.figure(figsize=(8, 5))
    sns.barplot(data=sold, x="category_name", y="net_revenue", estimator="sum", errorbar=None, color="#2463eb")
    plt.xticks(rotation=25, ha="right")
    plt.title("Realized revenue by category")
    plt.tight_layout()
    plt.savefig(CHARTS / "category_revenue.png", dpi=150)
    plt.close()
    plt.figure(figsize=(8, 5))
    sns.boxplot(data=sold.sample(min(5000, len(sold)), random_state=42), x="discount_band", y="profit")
    plt.title("Line profit distribution by discount band")
    plt.tight_layout()
    plt.savefig(CHARTS / "profit_by_discount.png", dpi=150)
    plt.close()
    print(f"Processed {len(fact):,} lines; realized revenue ${summary['revenue']:,.2f}; report: {REPORT}")


if __name__ == "__main__":
    main()
