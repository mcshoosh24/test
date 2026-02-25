# APICalls/

Scripts here **download raw data from external sources** and save to `raw_data_dir`. No transformation, filtering, or analysis logic — save data exactly as received.

## Naming Convention

```
<source>_<dataset>.py       e.g., bls_cpi.py, fred_trimmed_cpi.py, census_trade.py
```

Keep multiple related datasets in one file if they share the same API pattern. Split if they use different endpoints or exceed ~200 lines. Multiple sources feeding the same analysis get separate scripts — merging happens in DataProcessing/.

## Mistakes to Avoid

- Don't clean, filter, or reshape data here — that's DataProcessing/
- Don't merge data from multiple sources — download each separately
- Don't forget to register in `pipeline.py` under `API_SCRIPTS`
- Don't hardcode paths — use `raw_data_dir` from Tools
