# DataProcessing/

Scripts here **transform raw data into clean, analysis-ready datasets**. Read from `raw_data_dir` or `meta_data_dir`, save to `processed_data_dir`.

## Naming Conventions

### Scripts
| Prefix | Use when the script... | Example |
|--------|------------------------|---------|
| `compute_` | Derives new metrics (z-scores, contributions, weights) | `compute_abnormality_scores.py` |
| `merge_` | Joins multiple raw tables into one | `merge_series_metadata.py` |
| `reshape_` | Pivots or restructures without adding new columns | `reshape_monthly_wide.py` |
| `validate_` | Runs quality checks and flags issues | `validate_series_coverage.py` |

### Output CSVs
```
<subject>_<grain_or_shape>.csv    e.g., expenditure_contributions_monthly.csv
```
If a script produces multiple outputs, share a common prefix matching the script's subject.

## Dependency Management

Avoid reading from another DataProcessing script's output — this creates intra-phase dependencies. When unavoidable, document it in `pipeline.py` next to the script entry. Use shared utility functions in `Tools/util_*.py` to avoid duplicating raw-data-loading logic.

## Best Practices

- **Keep CSVs numeric** — save raw values (`6542.0`), not formatted strings (`"6,542"`). Presentation layer handles formatting.
- **Column names are a contract** — downstream consumers (Analysis scripts, QMD files) depend on exact names. Mismatches cause runtime errors.
- **One concern per script** — split outputs that serve different purposes. Keep together outputs always consumed together.
The BLS API returns `"-"` (a literal dash string) for missing or not-yet-released observations. Never call `float(record["value"])` directly — always guard it:
```python
try:
    value = float(record["value"])
except (ValueError, TypeError):
    continue  # skip missing/suppressed observations
```
Failing to do this causes `ValueError: could not convert string to float: '-'` at runtime.

## Mistakes to Avoid

- Don't create charts or visualizations — that's Analysis/
- Don't put reusable functions in scripts — move to `Tools/util_*.py`
- Don't forget to register in `pipeline.py` under `PROCESSING_SCRIPTS`
