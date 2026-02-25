# Chartbook Guide

Quarto chartbooks (.qmd → PDF). Content area is ~7.5" wide × 10" tall. No functions defined in QMD files — keep logic in Analysis/ scripts. Do not modify the YAML front matter header.

---

## Inserting Content

### Setup Block

Every QMD starts with this:

```
```{python}
#| echo: false
import logging
logging.disable(logging.CRITICAL)

from pathlib import Path
import sys
from IPython.display import Image, Markdown

try:
    from us_cpi.Tools import exports, processed_data_dir, raw_data_dir
except ImportError:
    project_root = Path("..").resolve()
    sys.path.insert(0, str(project_root))
    from Tools import exports, processed_data_dir, raw_data_dir
```
```

### Charts

```
**Chart Title**

```{python}
#| echo: false
#| out-width: 100%
Image(filename=exports.get("chart_name.png"))
```
```

- `exports.get("filename")` finds the most recently modified match across all `Output/` folders
- Title goes **above** the code block as bold markdown — never baked into the image
- **Titles must include units/context** since charts have no axis labels — e.g., `**Change in purchases ($bn)**` or `**Pass-through (pp) vs y-o-y change (%)**`
- `#| out-width: 100%` for full-width; `#| out-height: 70%` to constrain height

### Inline Values

Use `` `{python} expression` `` for single values in headings, bullets, and table cells:

```
### Series Name (CODE) — RI: `{python} ri['CODE']`%
- `{python} headline['headline_sentence']`
| Col | `{python} f"{val:.2f}"` |
```

Data must be loaded in an earlier code block.

### Static Tables

For fixed-structure tables, write markdown and fill cells with inline Python:

```
| Category | `{python} months[0]` | `{python} months[1]` |
|-----------|---:|---:|
| Core Goods | `{python} f"{cg[0]:.2f}"` | `{python} f"{cg[1]:.2f}"` |
| **Headline** | **`{python} f"{hl[0]:.2f}"`** | **`{python} f"{hl[1]:.2f}"`** |
```

### Dynamic Tables with `Markdown()`

For data-driven tables (variable number of rows), build as a string and render:

```
```{python}
#| echo: false
t = pd.read_csv(exports.get("table_data.csv"))
lines = ["| | |", "|:---|---:|"]
for _, r in t.iterrows():
    name = f"**{r['item_name']}**" if r['is_header'] else r['item_name']
    lines.append(f"| {name} | |")
    lines.append(f"| &nbsp;&nbsp;Metric 1 | {r['value1']:.1f} |")
Markdown("\n".join(lines))
```
```

- `Markdown()` must be the **last expression** in the code block
- Use `&nbsp;&nbsp;` for indented sub-rows
- Data sources: `exports.get("file.csv")` for analysis outputs, `processed_data_dir / "file.csv"` for pipeline outputs
- Side-by-side tables: wrap two tables in `::: {layout-ncol=2} ... :::`

### General Rules

- `#| echo: false` on every code block
- Every page ends with `{{< pagebreak >}}` (except the last)
- `plt.close(fig)` after saving charts to prevent memory leaks

---

## Common Layout Templates

Suggestions — feel free to mix, adapt, or create new layouts. Quarto's `layout` attribute is flexible.

### Executive Summary

`layout="[[40, -2, 58], [100]]"` — bullets + chart on top, full-width chart below.

```
┌──────────────────┬──┬─────────────────────────┐
│   Bullet points  │  │   Chart + small table    │
│   ~40% width     │  │   ~58% width             │
├──────────────────┴──┴─────────────────────────┤
│   Full-width chart                             │
└────────────────────────────────────────────────┘
```

```
::: {layout="[[40, -2, 58], [100]]"}

:::: {#top-left}
- Bullet 1
- Bullet 2
::::

:::: {#top-right}
**Chart Title**
```{python}
Image(filename=exports.get("chart.png"))
```
::::

\vspace{0.3cm}

:::: {#bottom}
**Bottom Chart Title**
```{python}
Image(filename=exports.get("bottom_chart.png"))
```
::::

:::
```

### Thematic (Two Charts)

Two full-width charts stacked vertically. Size at `figsize=(8, 4.5)` so both fit.

```
# Theme Title

**Chart 1 title**

```{python}
#| echo: false
#| out-width: 100%
Image(filename=exports.get("theme_chart_1.png"))
```

**Chart 2 title**

```{python}
#| echo: false
#| out-width: 100%
Image(filename=exports.get("theme_chart_2.png"))
```
```

### Deep Dive (Chart + Chart + Table)

`layout="[[100], [55, 45]]"` — overview chart on top, comparison chart + table below.

```
::: {layout="[[100], [55, 45]]" layout-valign="top"}

```{python}
#| echo: false
Image(filename=exports.get("overview_chart.png"))
```

:::: {}
**Comparison chart title**

```{python}
#| echo: false
Image(filename=exports.get("comparison_chart.png"))
```
::::

:::: {}
```{python}
#| echo: false
t = table_data['key']
lines = ["| | |", "|:---|---:|"]
for _, r in t.iterrows():
    lines.append(f"| **{r['name']}** | |")
    lines.append(f"| &nbsp;&nbsp;Metric | {r['val']:.2f} |")
Markdown("\n".join(lines))
```
::::

:::
```

Adjust split ratio: `[55, 45]`, `[60, 40]`, or `[50, 50]` depending on content.

### Detail (4 Charts Per Page)

~4 charts per page with `###` headings. Insert `{{< pagebreak >}}` after every 4th.

```
## Category Name

### Series 1 (CODE1) — Weight: `{python} weights['CODE1']`%

```{python}
Image(filename=exports.get("category_CODE1.png"))
```

### Series 2 (CODE2) — Weight: `{python} weights['CODE2']`%

```{python}
Image(filename=exports.get("category_CODE2.png"))
```

{{< pagebreak >}}
```

### Suggested Page Order

1. **Executive Summary** — Key takeaways, headline chart, data table
2. **Thematic pages** — Focused analytical views on specific topics
3. **Deep Dive pages** — Category-level breakdown with charts and table
4. **Detail pages** — Individual series charts, 4 per page
