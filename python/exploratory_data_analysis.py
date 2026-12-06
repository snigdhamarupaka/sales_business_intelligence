"""EDA helpers; the executable notebook is the primary narrative."""
from src.analysis import load_sources, prepare_fact, summarize

tables = load_sources()
sales = prepare_fact(tables)
print(sales.groupby("region_name")[["realized_revenue", "realized_profit"]].sum().sort_values("realized_profit", ascending=False))
print(summarize(sales, tables)["data_quality"])
