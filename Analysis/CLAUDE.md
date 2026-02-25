# Analysis/

Scripts here **produce charts, tables, and narrative text** for the chartbook. Read from `processed_data_dir`, save via `AnalysisSession` to `Output/`.

## Naming Conventions

### Scripts
| Prefix | Output | Example |
|--------|--------|---------|
| `chart_` | A single chart (one PNG) | `chart_treemap.py` |
| `charts_` | Multiple related charts (several PNGs) | `charts_category_detail.py` |
| `table_` | A data table (CSV) | `table_summary_stats.py` |
| `text_` | Narrative sentences or bullet points | `text_abnormality_sentences.py` |

### Output Files
If a script produces multiple outputs, filenames should share a common prefix:
```
charts_category_detail.py  →  category_detail_housing.png
                           →  category_detail_energy.png
```
Use short codes (series IDs) in filenames, not human-readable names.

## Output Filenames Are a Contract
The chartbook's `exports.get("filename.png")` calls depend on exact filenames. Renaming an output breaks the QMD.

## Figsize Must Match QMD Placement
| QMD placement | figsize | Use case |
|---------------|---------|----------|
| Full-width, two per page | `(8, 4.5)` | Most thematic pages |
| Full-width, one per page | `(8, 6)` | Overview charts on deep-dive pages |
| Half-width (side-by-side) | `(5, 5)` | Comparison charts paired with a table |

## Titles and Axis Labels
- **No titles on charts** — titles are added in the `.qmd` file as bold markdown, not in the image.
- **No axis labels** — units and context go in the `.qmd` title (e.g., `**Imports ($bn, sa)**`).

## Mistakes to Avoid

- Don't add titles or axis labels to charts — these belong in the `.qmd` file
- Don't compute metrics here — z-scores, rolling averages, merges belong in DataProcessing/
- Don't pre-format numeric values in output CSVs — keep them numeric for the QMD to format
- Don't overload charts — use small multiples (4 per page) instead of 12 overlapping lines
- Don't forget to register in `pipeline.py` under `ANALYSIS_SCRIPTS`
- Don't forget `plt.close(fig)` after saving — prevents memory leaks during batch generation
