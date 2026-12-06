# Northstar Retail | Business Insights

> Evidence generated from the included deterministic synthetic dataset. Sales KPIs include **Completed** orders only; Returned and Cancelled orders are tracked separately and excluded from realized revenue/profit. Monetary values are USD.

## Executive scorecard

| KPI | Result |
|---|---:|
| Realized revenue | $2,712,470.16 |
| Realized profit | $1,216,697.16 |
| Profit margin | 44.9% |
| Completed orders | 8,354 |
| Average order value | $324.69 |
| Repeat-customer rate | 65.0% |
| Returned / cancelled orders | 369 / 277 |

## Findings

### Category mix
| Category | Revenue | Profit | Margin |
|---|---:|---:|---:|
| Fitness | $717,003.77 | $298,058.77 | 41.6% |
| Technology | $650,774.49 | $284,263.49 | 43.7% |
| Home & Living | $541,363.96 | $260,671.96 | 48.2% |
| Outdoor | $513,931.52 | $239,316.52 | 46.6% |
| Office Supplies | $289,396.42 | $134,386.42 | 46.4% |

The leading category by revenue is **Fitness** at $717,003.77; prioritize in-stock availability and cross-sell complementary items. Protect margin as well as sales: category margins differ, so use profit and margin as companion measures.

### Regional profitability
| Region | Revenue | Profit | Margin |
|---|---:|---:|---:|
| North | $568,991.43 | $261,287.43 | 45.9% |
| West | $583,293.96 | $258,854.96 | 44.4% |
| South | $560,418.45 | $254,334.45 | 45.4% |
| East | $531,550.48 | $236,346.48 | 44.5% |
| Central | $468,215.85 | $205,873.85 | 44.0% |

**North** ranks first for profit at $261,287.43. Compare its margin (45.9%) with other regions before reallocating spend; higher scale alone does not establish better unit economics.

### Customer segments
| Segment | Revenue | Revenue share |
|---|---:|---:|
| Consumer | $1,377,781.50 | 50.8% |
| Corporate | $837,427.81 | 30.9% |
| Small Business | $497,260.85 | 18.3% |

The largest revenue segment is **Consumer** (50.8% of realized sales). Build retention and replenishment campaigns for this group while monitoring contribution margin.

### Seasonality and product decline
The highest-revenue month in the observed period is **2023-05** ($75,317.07); the lowest is **2025-10** ($28,639.75). Use this five-year history to plan inventory and promotional calendars, but validate recurring seasonality against a full monthly series.

Summing completed sales across all five years gives these strongest calendar months:

| Calendar month | Five-year revenue |
|---|---:|
| May | $291,652.59 |
| March | $279,626.50 |
| April | $274,214.19 |

The five weakest 2025-versus-2024 product revenue changes are:

| Product | 2024 revenue | 2025 revenue | YoY |
|---|---:|---:|---:|
| Area Rug | $11,553.98 | $6,260.16 | -45.8% |
| Bench Press | $43,434.93 | $32,404.19 | -25.4% |
| USB-C Hub | $4,397.84 | $3,311.86 | -24.7% |
| Coffee Maker | $12,105.63 | $9,413.78 | -22.2% |
| Whiteboard | $9,241.81 | $7,460.07 | -19.3% |

Treat declining products as a review queue, not proof of causal demand loss; investigate stockouts, assortment changes and return rates before discontinuing.

### Discounts and margin
| Discount band | Revenue | Profit | Margin |
|---|---:|---:|---:|
| 0-4.9% | $1,291,186.18 | $623,569.18 | 48.3% |
| 5-14.9% | $896,241.84 | $396,795.84 | 44.3% |
| 15-24.9% | $451,435.15 | $174,701.15 | 38.7% |
| 25%+ | $73,606.99 | $21,630.99 | 29.4% |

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
