# Changelog

All notable changes to this project will be documented in this file.

<!--
## How to use this changelog

1. Add new entries under the [Unreleased] section as you make changes
2. When releasing a version, rename [Unreleased] to the version number with date
3. Create a new empty [Unreleased] section at the top
4. Tag each entry with one of: [Major], [Medium], [Minor], [Bug Fix]
-->

## [Unreleased]




## [1.0.0] - YYYY-MM-DD
- Initial release

---

## Template History

### [1.4.0] - 2026-02-25
- [Large] Migrate chartbook data pattern from module imports to `exports.get()`: fold 2025 PPI movement table logic into `ppi_increase_analysis.py`, delete `example_chartbook_analysis.py`, rewrite `example_chartbook.qmd` to load CSVs via `exports.get()`, and remove dual import pattern and Chartbook Analysis Modules section from `CLAUDE.md`

### [1.3.0] - 2026-02-24
- [Large] Replace `gm-datatools` dependency with local `Tools/util_fred_api.py`; move FRED API key to `api_keys.py`; export FRED functions from `Tools/__init__.py`; update `APICalls/example_fred.py` to import from `Tools`

### [1.2.1] - 2026-02-24
- [Minor] Add CLAUDE.md files into APICalls, DataProcessing, Analysis, and Chartbook folders
- [Minor] Add instructions to not include X-and Y-axis labels and to place the units in the title in qmd file

### [1.2.0] - 2026-02-12
- [Minor] Add configurable `frequency` parameter to `get_bea_dir()` in `util_bea_api.py` (supports M/Q/A, defaults to monthly)
- [Medium] Add `util_treasury_api.py` — Treasury Fiscal Data API client with caching, pagination, and convenience functions
- [Bug Fix] Replace `print()` debug statements with proper `logging` in `util_bea_api.py`
- [Minor] Export Treasury API utilities in `Tools/__init__.py`
- [Minor] Add `example_treasury_dts.py` and `example_treasury_mts.py` example APICalls scripts
- [Minor] Add explicit `frequency='M'` to `example_bea.py` calls to surface the new parameter

### [1.1.3] - 2026-02-10
-[Small] Update chart instructions in CLAUDE.MD

### [1.1.2] - 2026-02-06
-[Small] Consolidate CHANGELOG

### [1.1.1] - 2026-02-02
- [Small] Add project-level CLAUDE.md

### [1.1.0] - 2026-01-30
- [Medium] `_copy_package_files` now always overwrites existing files and directories instead of skipping them

### [1.0.0] - 2025-XX-XX
- Initial release with core functionality
