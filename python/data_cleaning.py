"""Command-line entry point for the validated cleaning and feature pipeline."""
from src.analysis import load_sources, prepare_fact

if __name__ == "__main__":
    source_tables = load_sources()
    cleaned_sales = prepare_fact(source_tables)
    print(f"Validated {len(cleaned_sales):,} fact rows; {cleaned_sales.isna().sum().sum()} missing feature values.")
