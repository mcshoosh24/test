# Greenmantle Data Science Template

## Quick Start

If you don't have uv or quarto installed, jump to [Setup](#setup)

### Using as a Template (Standalone)
1. **Set up uv** `uv venv --seed`
2. **Activate venv**: `source .venv/bin/activate` (On Windows: `.venv\Scripts\activate`)
3. **Install dependencies**: `uv sync`
4. **Customize template**:
   - In `pyproject.toml` replace`greenmantle-datascience-template` with the repository name. Then adjust the package names. NOTE: "-" in package names becomes "_". 
   - In `pipeline.py` edit the class name
   - In `main.py` edit 'example_chartbook.qmd' with the correct qmd file names. (there are two instances)
   - In /Chartbook/`example_chartbook.qmd` edit the import section  
   - in `CLAUDE.MD` update the name of the class 

### High-level Overview

**1. Write Scripts** in appropriate directories:
- `APICalls/` - Data collection scripts
- `DataProcessing/` - Data cleaning scripts
- `Analysis/` - Analysis scripts

**2. Add Script Names** to `pipeline.py` customization section


### Using as a Package 
1. **Install from GitHub**:
   ```bash
   uv add git+https://github.com/liamhaller/greenmantle-datascience-template.git #EDIT
   ```

2. **Basic Usage**:
   ```python
   from greenmantle_datascience_template import GreenmantlePipeline #EDIT
   pipeline = GreenmantlePipeline() #EDIT
   pipeline.help()
   pipeline.run_pipeline()
   pipeline.generate_chartbook(qmd_filename="example_chartbook.qmd", run_pipeline=True) #EDIT
   ```

3. **Updating/Removing**:
   ```bash
   # Remove if you need to pull latest changes
   uv remove greenmantle-datascience-template #EDIT
   uv add git+https://github.com/liamhaller/greenmantle-datascience-template.git #EDIT
   ```

# Using This Template
## 1. Path Management

The template provides centralized path management through `Tools/path_management.py`. 
All paths are automatically configured for both standalone and package modes. They should be used to load and save data to ensure
that the project will work bot as a template and as a package. 

### Available Path Variables
```python
from Tools import (
    raw_data_dir,        # Data/raw/
    processed_data_dir,  # Data/processed/
    meta_data_dir,       # Data/meta/
    Output_dir,          # Output/
    Analysis_dir,        # Analysis/
    get_logger
)
```

### Common Usage Patterns
**Loading Data:**
```python
import pandas as pd
from Tools import raw_data_dir, processed_data_dir

# Load raw data
raw_df = pd.read_csv(raw_data_dir / "api_response.csv")

# Load processed data
clean_df = pd.read_csv(processed_data_dir / "cleaned_data.csv")
```

**Saving Data:**
```python
# Save raw API response
raw_df.to_csv(raw_data_dir / "bls_ppi_2024.csv", index=False)

# Save processed data
processed_df.to_csv(processed_data_dir / "clean_ppi.csv", index=False)
```

**Saving Analysis:**
Use `AnalysisSession` for organized, timestamped outputs:

```python
from Tools import create_analysis_session

# Create session at module level
session = create_analysis_session("my_analysis")

# Save files to organized directory
session.dir  # Returns: Output/my_analysis/2025-08-13_15-30-45/
chart_path = session.dir / "my_chart.png"
plt.savefig(chart_path)
```

**Retrieving Saved Outputs:**
Use `exports` to retrieve the most recent version of any saved file:

```python
from Tools import exports

# Get path to a saved file (finds most recent version automatically)
chart_path = exports.get("my_chart.png")

# Load saved data
df = pd.read_csv(exports.get("results.csv"))

# Discover what's available
exports.list_analyses()                # List all analysis folders
exports.list_files("my_analysis")      # List files in an analysis
```

This is useful in Quarto chartbooks to display pre-saved charts:
```python
from Tools import exports
from IPython.display import Image
Image(filename=exports.get("my_chart.png"))
```

In package mode, access exports via the pipeline object:
```python
from greenmantle_datascience_template import GreenmantlePipeline

pipeline = GreenmantlePipeline()
pipeline.run_pipeline()

# Retrieve outputs via pipeline.exports
chart_path = pipeline.exports.get("my_chart.png")
```


## 2. Import Patterns

The template uses two import patterns depending on the file type:

### Standard Pattern (Most Files)
Use this for scripts in `APICalls/`, `DataProcessing/`, and most `Analysis/` files:

```python
from pathlib import Path
import sys

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from Tools import raw_data_dir, processed_data_dir, get_logger

logger = get_logger(__name__)
```

### Dual Import Pattern (Quarto-Compatible Files)
Use this for files that will be imported by QMD notebooks (like chartbook analysis):

```python
# Dual import pattern for Quarto compatibility
import os
if os.environ.get('GREENMANTLE_BASE_DIR'):
    # Package mode - environment variable is set, use package import
    from greenmantle_datascience_template.Tools import processed_data_dir
else:
    # Standalone mode - no environment variable, use local Tools
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root))
    from Tools import processed_data_dir
```

## 3. Logging
All scripts should use the centralized logging system:

```python
from Tools import get_logger

logger = get_logger(__name__)

# Now use logger.info(), logger.error(), etc.
logger.info("Starting analysis...")
logger.error("Something went wrong!")
```



## 4. Edit `pipeline.py`
```python
# Add/remove script names from these lists
API_SCRIPTS = [
    "your_api_script.py",  # Add your API collection scripts
]

PROCESSING_SCRIPTS = [
    "your_processor.py",   # Add your data processing scripts
]

ANALYSIS_SCRIPTS = [
    "your_analysis.py",    # Add your analysis scripts
]
```

## 5 Update Menu Options in `main.py`
```python
# Add new pipeline options to the menu
print("1. Your Custom Pipeline (Description)")
elif choice == '1':
    success = pipeline.run_pipeline()
```

## 6. Version History
- **`CHANGELOG.md`** — Tracks changes to your project. Add an entry under `[Unreleased]` whenever a change is made, tagged with `[Major]`, `[Medium]`, `[Minor]`, or `[Bug Fix]`. The **Template History** section at the bottom tracks the template version — do not modify it.

# Setup

## 1. Install uv (if not already installed)
**On macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**On Windows:**
```bash
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Alternative:** Install via pip
```bash
pip install uv
```

## 2. Download Quarto

Quarto is a scientific publishing system built on Pandoc that allows you to combine code, text, and visualizations. It supports Python, R, Julia, and JS.

**Download Quarto:** https://quarto.org/docs/download/

Choose the appropriate installer for your operating system:
- **macOS**: Download the `.pkg` installer
- **Windows**: Download the `.msi` installer
- **Linux**: Download the `.deb` or `.tar.gz` package

**Install TinyTeX (required for PDF output):**
```bash
quarto install tinytex
```
*Note: If you prefer, you may install TeXLive or another TeX distribution instead.*

## 3. Create New Project from Template

**Use GitHub's "Use this template" button - don't clone this repository directly.**

```bash
# After creating your new repository from the template
git clone <your-new-repository-url>
cd your-project-name

# Create virtual environment with pip/setuptools for compatibility
uv venv --seed
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install all dependencies (creates uv.lock if it doesn't exist)
uv sync

# Note: All subdirectories (APICalls/, DataProcessing/, Analysis/, Chartbook/, Tools/)
# are installed as importable packages. All reusable utility functions should be placed in Tools/
```

## 4. Managing Dependencies

### Adding/removing Dependencies
```bash
# Add a new dependency (updates pyproject.toml and uv.lock)
uv add pandas numpy matplotlib

# Add from specific sources
uv add "requests>=2.25.0"
uv add git+https://github.com/user/repo.git
```

```bash
# Remove dependencies
uv remove pandas matplotlib

```

### Syncing Dependencies
```bash
# Install/update all dependencies from uv.lock
# Run this after cloning or when uv.lock changes
uv sync

# Update all dependencies to latest compatible versions
uv sync --upgrade
```

**Key Points:**
- `uv add/remove` automatically updates both `pyproject.toml` and `uv.lock`
- `uv sync` installs exact versions from `uv.lock` for reproducible environments
- `uv sync --upgrade` updates dependencies to latest compatible versions (useful when starting new projects from template)
- Always commit both `pyproject.toml` and `uv.lock` to version control



