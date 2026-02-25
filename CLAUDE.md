# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

This repository follows the Greenmantle Data Science Template structure. All work must conform to the rules below.

## Commands

```bash
# Setup
uv venv --seed && source .venv/bin/activate && uv sync

# Run pipeline interactively
python main.py

# Run pipeline programmatically
python -c "from pipeline import GreenmantlePipeline; GreenmantlePipeline().run_pipeline()"

# Generate chartbook PDF (requires Quarto + TinyTeX)
python -c "from pipeline import GreenmantlePipeline; GreenmantlePipeline().generate_chartbook(qmd_filename='example_chartbook.qmd')"
```

## Rules

### Dependency Management
- Always use `uv` for dependency management. Never use `pip install` directly.
- Add packages with `uv add <package>`. Remove with `uv remove <package>`.
- After cloning or when `uv.lock` changes, run `uv sync`.

### Directory Structure and Data Flow
All code must be placed in the correct directory based on its purpose. Do not mix concerns across directories.

1. **APICalls/** — Data downloading and collection ONLY. Scripts here fetch data from external sources (APIs, web scraping, file downloads) and save directly to `raw_data_dir`. No transformation or analysis logic belongs here.
2. **DataProcessing/** — Transformation of raw data into clean, analysis-ready datasets ONLY. Scripts here read from `raw_data_dir` and save to `processed_data_dir`. No API calls or visualization logic belongs here.
3. **Analysis/** — Final visualizations, tables, and presentation-ready outputs ONLY. Scripts here read from `processed_data_dir`, produce charts/tables, and save them using `AnalysisSession`. These outputs are what appear in the chartbook.
4. **Chartbook/** — Quarto `.qmd` files that assemble the final PDF report. Chartbooks retrieve pre-saved analysis outputs using `exports.get()`. They do NOT run analysis themselves — they only display results. Quarto imports and runs these independently from the pipeline.
5. **Tools/** — Shared utilities and reusable functions. All reusable code belongs here. Do not create utility functions inside APICalls/, DataProcessing/, or Analysis/.

### No Intra-Phase Dependencies
Scripts within the same phase (APICalls/, DataProcessing/, or Analysis/) MUST be independent of each other. A DataProcessing script must never depend on the output of another DataProcessing script. An Analysis script must never depend on another Analysis script having run first. The same applies within APICalls/.

Dependencies are only allowed **across** phases following the pipeline order: APICalls → DataProcessing → Analysis. For example, a DataProcessing script may depend on an APICalls script's output, and an Analysis script may depend on a DataProcessing script's output.

If you find yourself needing one script's output as input to another script in the same directory, either combine them into a single script or move the upstream logic to the prior phase.

### Saving and Retrieving Outputs
- Analysis scripts MUST save outputs using `AnalysisSession`:
  ```python
  from Tools import create_analysis_session
  session = create_analysis_session("my_analysis")
  plt.savefig(session.dir / "my_chart.png")
  ```
- Chartbook `.qmd` files MUST retrieve outputs using `exports.get()`:
  ```python
  from Tools import exports
  Image(filename=exports.get("my_chart.png"))
  ```
- Never hardcode paths to timestamped output directories. Always use `exports.get()` to find the most recent version.

### Path Management
- Always use the centralized path variables from `Tools/path_management.py`. Never construct data paths manually.
  ```python
  from Tools import raw_data_dir, processed_data_dir, meta_data_dir, Output_dir
  ```
- `Data/` and `Output/` are git-ignored. `Data/meta/` is included in the package for metadata files.

### Creating New Scripts
Every script in APICalls/, DataProcessing/, and Analysis/ must follow this structure:
```python
from pathlib import Path
import sys

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from Tools import get_logger  # plus any path variables needed
logger = get_logger(__name__)


def main():
    """Script entry point — called by the pipeline."""
    # ... script logic ...


if __name__ == "__main__":
    main()
```
- The `main()` function is required. The pipeline calls it via `importlib`.
- After creating a script, you MUST register it in `pipeline.py` by adding the filename to `API_SCRIPTS`, `PROCESSING_SCRIPTS`, or `ANALYSIS_SCRIPTS`. A script that is not registered will never run. This step is not optional.
- If the script adds a new pipeline option, also update `main.py` with a corresponding menu entry.

### Charts

#### Titles and Axis Labels
- **Do NOT add titles to charts.** Titles are placed in the `.qmd` file as bold markdown above the chart image, not baked into the image.
- **Do NOT add axis labels** (`ax.set_xlabel()`, `ax.set_ylabel()`). Units and context must be conveyed in the chart title in the `.qmd` file — e.g., `**Change in purchases ($bn)**` or `**Pass-through (pp) vs y-o-y change (%)**`.

#### Formatting and Saving
- All matplotlib charts MUST call `gm_formatting(ax=ax)` after plotting data but before adding custom legends or title overrides. This applies Greenmantle fonts (EB Garamond for body, Garamond Small Caps for titles), removes unnecessary tick marks and spines, adds the GM logo watermark, and sets the standard color cycle.
- Save all matplotlib charts at `dpi=400` with `bbox_inches='tight'`.
- Always call `plt.tight_layout()` before saving.
- Always call `plt.close(fig)` after saving to prevent memory leaks during batch generation.

#### Fonts
- All text on charts MUST use the Greenmantle font family. `gm_formatting()` handles tick labels and axis labels automatically. For any custom text elements (annotations, manual legends, titles), load font properties from `Tools/assets/fonts/`:
  ```python
  import matplotlib.font_manager as fm
  from Tools import assets_dir
  font_path = assets_dir / 'fonts'
  g_fprop = fm.FontProperties(fname=str(font_path / 'EBGaramond-VariableFont_wght.ttf'), size=14)
  title_fprop = fm.FontProperties(fname=str(font_path / 'garamond_small_caps.ttf'), size=14)
  ```
- Do not use matplotlib default fonts (`sans-serif`, `DejaVu Sans`, etc.) anywhere on a chart. If text appears without Garamond, it is a bug.

#### Color Palette
- Use the Greenmantle color palette for all charts. The primary colors are:
  ```python
  '#4e81bd'  # Blue (primary)
  '#c44536'  # Red
  '#7a9a8a'  # Sage green
  '#505c54'  # Dark gray-green
  '#cabd8f'  # Tan
  ```
  Extended palette (for 8+ category charts): `'#8b5a2b'`, `'#6b4c9a'`, `'#d4a574'`
- The `gm_formatting()` default cycle is `['black', '#cabd8f', '#4e81bd', '#505c54', '#003845', '#696a6d']`. Override this with `gm_formatting(ax=ax, color=[...])` when the chart requires specific category-to-color mappings.
- Never use matplotlib's default color cycle (`#1f77b4`, `#ff7f0e`, etc.) — it clashes with Greenmantle branding.

#### Legends
- Position legends below the chart: `ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), frameon=False, ncol=3)`.
- Use Garamond font for legend text: pass `prop=g_fprop` to `ax.legend()`.
- For charts where `gm_formatting()` auto-generates a legend and you need a custom one instead, create legend handles manually with `matplotlib.lines.Line2D` or `matplotlib.patches.Patch`.

#### Logo
- `gm_formatting()` adds the GM logo by default (`show_logo=True`). Disable with `show_logo=False` only for small or crowded charts where the logo would obscure data (e.g., small bar charts, strip plots).

### Import Patterns
All imports must go at the top of the file. Never place import statements inside functions, loops, or other blocks.

**Standard pattern** (APICalls/, DataProcessing/, Analysis/):
```python
from pathlib import Path
import sys
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
from Tools import raw_data_dir, get_logger
```

### Chartbook Content (`.qmd` files)
Chartbooks display two types of content: **charts** and **tables**.

**Charts** — Retrieve pre-saved images using `exports.get()`:
```{python}
from IPython.display import Image
Image(filename=exports.get("my_chart.png"))
```

**Tables** — Build a markdown pipe table programmatically from a DataFrame and render it with `Markdown()`. This approach iterates over rows dynamically so the table adapts to the data without hardcoded row counts or inline expressions:
```{python}
from IPython.display import Markdown

df = pd.read_csv(exports.get("data.csv"))

header = "| Name | Value |"
sep    = "|------|------:|"
rows = []
for _, r in df.iterrows():
    rows.append(f"| {r['Name']} | {r['Value']:.1f} |")

table_md = "\n".join([header, sep] + rows)
Markdown(table_md)
```
This is preferred over the inline `` `{python} expr` `` syntax for tables because:
- It scales to any number of rows without duplicating markup per row.
- Column formatting is controlled in one place (the f-string in the loop).
- The table structure is readable and maintainable.

Inline `` `{python} expr` `` is still appropriate for inserting single values into prose, e.g.: `*Analysis Period: `{python} analysis_period`*`

### Changelog
- After completing a set of changes, ask the user whether to update `CHANGELOG.md`. Do not silently skip this step.
- Entries go under the `[Unreleased]` section and must be tagged: `[Major]`, `[Medium]`, `[Minor]`, or `[Bug Fix]`.
- Do not modify the **Template History** section at the bottom of `CHANGELOG.md` — that tracks the template version, not the project.

### Customization Points
Lines marked with `#EDIT` in the codebase are template markers indicating spots to modify when first adapting the template for a new project. Do not add new `#EDIT` comments — they are part of the template, not a general convention.

### Sandbox/
Use `Sandbox/` for experimentation and development scratch work. Files here are not part of the pipeline and are not imported anywhere.

## Architecture Reference

### Pipeline Flow
```
APICalls/ → Data/raw/ → DataProcessing/ → Data/processed/ → Analysis/ → Output/[name]/[timestamp]/ → Chartbook/ → PDF
```
Orchestrated by `GreenmantlePipeline` in `pipeline.py`. The pipeline runs all three phases sequentially. Chartbook generation is a separate step that renders Quarto `.qmd` files to PDF.

### Dual-Mode Operation
The pipeline automatically detects standalone vs package mode. In package mode, `GREENMANTLE_BASE_DIR` env var is set and all paths resolve relative to the user's output directory. You do not need to handle this distinction — `Tools/path_management.py` manages it.

### Key Tools/ Utilities
- **path_management.py** — All path variables. Uses `GREENMANTLE_BASE_DIR` to switch modes.
- **util_save_output.py** — `AnalysisSession` for timestamped output directories.
- **util_exports.py** — `Exports` class to retrieve most recent saved files.
- **util_logging.py** — `get_logger(__name__)` with file output to `Output/logs/`.
- **gm_formatting.py** — Greenmantle-branded chart styling.
- **api_keys.py** — API credential management.
- **util_bls_api.py / util_bea_api.py / util_census_api.py** — API client wrappers.
