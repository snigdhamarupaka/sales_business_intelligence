# Archived project files

These files are retained for reproducibility or as a record of earlier project approaches. They are not part of the beginner-friendly main workflow.

- `generator/generate_dataset.py` is the original deterministic synthetic data generator. Run it from the repository root with `python .\archive\generator\generate_dataset.py` to regenerate the CSVs under `dataset/raw/`.
- `legacy_processed/` contains the former flattened fact file, dimension exports, and KPI summary. The current cleaning notebook exports `dataset/cleaned_sales.csv`.
- `legacy_automation/`, `legacy_sql/`, and `legacy_tests/` retain earlier pipeline automation, duplicate scripts, and the test harness.
- `legacy_powerbi/` contains the previous multi-page dashboard specification.
- `tableau/` contains the removed Tableau specification and screenshots note.
