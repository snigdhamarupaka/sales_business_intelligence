# Northstar Retail: Business Insights

All results below are calculated from the included **synthetic** dataset. Revenue and profit include only `Completed` orders; Returned and Cancelled orders are reported separately. Values are USD. These descriptive results do not represent a real retailer and do not establish causation.

## 1. Which category generates the most revenue?

- **Actual result:** Fitness generated **$717,003.77** in revenue and **$298,058.77** in profit, the highest category revenue. Its profit margin was **41.6%**.
- **Interpretation:** Fitness is the largest revenue contributor in the observed synthetic data, but its margin is below Home & Living's 48.2%.
- **Recommendation:** Protect availability of strong-selling Fitness products and monitor profit margin alongside revenue before expanding promotions.

## 2. Which region is most profitable?

- **Actual result:** North generated the highest regional profit at **$261,287.43**, on **$568,991.43** revenue, with a **45.9%** margin.
- **Interpretation:** North leads by total profit. West has slightly higher revenue ($583,293.96) but lower profit ($258,854.96).
- **Recommendation:** Review North's product and customer mix for practices worth investigating elsewhere; compare costs and margins before changing regional investment.

## 3. Which customer segment generates the most revenue?

- **Actual result:** Consumer generated **$1,377,781.50**, or **50.8%** of realized revenue. Corporate generated $837,427.81 (30.9%); Small Business generated $497,260.85 (18.3%).
- **Interpretation:** Consumer is the largest segment by revenue in this dataset.
- **Recommendation:** Evaluate retention and relevant product recommendations for Consumer customers while tracking segment-level profit as well as sales.

## 4. How are discount levels associated with profitability?

- **Actual result:** Weighted profit margin was **48.3%** for 0-4.9% discounts, **44.3%** for 5-14.9%, **38.7%** for 15-24.9%, and **29.4%** for 25%+.
- **Interpretation:** Higher discount bands have lower observed weighted margins here; the difference between the lowest and highest bands is 18.9 percentage points. This comparison alone does not establish that discounting caused the difference.
- **Recommendation:** Review high-discount transactions and use a margin floor when evaluating future promotions. Compare product mix and costs before drawing causal conclusions.

## 5. What does the monthly sales trend show?

- **Actual result:** May 2023 was the highest individual month at **$75,317.07**; October 2025 was the lowest at **$28,639.75**. Across all five years combined, May was the highest calendar month at **$291,652.59**.
- **Interpretation:** Sales varied across the observed months. A single five-year synthetic sample is not enough to establish a recurring seasonal cause.
- **Recommendation:** Use the monthly chart as an inventory-planning discussion starter, then check future periods and operational context before scheduling promotions or stock changes.

## 6. Which products had the largest revenue declines from 2024 to 2025?

- **Actual result:** These five products had the largest negative revenue changes:

| Product | 2024 revenue | 2025 revenue | Change |
|---|---:|---:|---:|
| Area Rug | $11,553.98 | $6,260.16 | -45.8% |
| Bench Press | $43,434.93 | $32,404.19 | -25.4% |
| USB-C Hub | $4,397.84 | $3,311.86 | -24.7% |
| Coffee Maker | $12,105.63 | $9,413.78 | -22.2% |
| Whiteboard | $9,241.81 | $7,460.07 | -19.3% |

- **Interpretation:** These products declined in the generated data. The generator includes declining product demand by design, so this is not independent market evidence.
- **Recommendation:** In a real business, review stock availability, pricing, assortment, returns, and substitutions before considering a product change.

## 7. How common are repeat customers?

- **Actual result:** **325 of 500 customers (65.0%)** placed at least two completed orders. The denominator includes all customers in the customer table.
- **Interpretation:** The generated transactions include repeat purchasing, but the result is illustrative and does not indicate real-world retention.
- **Recommendation:** In a real dataset, validate customer identity and cohort definitions, then compare repeat purchase behavior by segment and acquisition period.

## KPI check

| KPI | Calculated result |
|---|---:|
| Completed-order revenue | $2,712,470.16 |
| Completed-order profit | $1,216,697.16 |
| Profit margin | 44.9% |
| Completed orders | 8,354 |
| Average order value | $324.69 |
| Returned orders | 369 |
| Cancelled orders | 277 |

## Definitions and limitations

- Net revenue = quantity × unit price × (1 − discount fraction).
- Profit = quantity × (unit price × (1 − discount fraction) − unit cost).
- Profit margin = total profit ÷ total net revenue (a weighted margin).
- Average order value = completed-order revenue ÷ distinct completed orders.
- Discounts use the same bands in Python and SQL: `[0, .05)`, `[.05, .15)`, `[.15, .25)`, `[.25, 1]`.
- Data is synthetic, fixed-seed, and not representative of a real market. Profit excludes overhead, shipping, taxes, and return recovery; returns and cancellations are order-level statuses.
