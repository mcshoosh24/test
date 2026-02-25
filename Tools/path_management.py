"""
Configuration and Path Management

Central configuration file for managing project paths and common imports
used across different analysis modules.

Supports both standalone and package modes:
- Standalone: Uses project root directory structure
- Package: Uses user-specified base directory from pipeline
"""

from pathlib import Path
import os


# Check if pipeline has set a custom base directory (package mode)
# The enviormental variable is set in pipeline.py
pipeline_base_dir = os.environ.get('GREENMANTLE_BASE_DIR')

if pipeline_base_dir:
    # Package mode: Use user-specified directory structure
    base_dir = Path(pipeline_base_dir)
    data_dir = base_dir / 'Data'
    processed_data_dir = data_dir / 'processed'
    raw_data_dir = data_dir / 'raw'
    meta_data_dir = data_dir / 'meta'
    Output_dir = base_dir / 'Output'
    user_chartbook_dir = base_dir / 'Chartbook'  # User's working chartbook directory (package mode)

    # Module directories for package mode (point to installed package files)
    project_root = Path(__file__).parent.parent  # Package root
    APICalls_dir = project_root / 'APICalls'
    DataProcessing_dir = project_root / 'DataProcessing'
    Analysis_dir = project_root / 'Analysis'
    Chartbook_dir = project_root / 'Chartbook'
    Tools_dir = Path(__file__).parent  # Tools directory is accessible via __file__
    assets_dir = Tools_dir / 'assets'

else:
    # Standalone mode: Use project root directory structure
    project_root = Path(__file__).parent.parent
    data_dir = project_root / 'Data'
    processed_data_dir = data_dir / 'processed'
    raw_data_dir = data_dir / 'raw'
    meta_data_dir = data_dir / 'meta'
    Output_dir = project_root / 'Output'

    # Module directories for standalone mode
    APICalls_dir = project_root / 'APICalls'
    DataProcessing_dir = project_root / 'DataProcessing'
    Analysis_dir = project_root / 'Analysis'
    Chartbook_dir = project_root / 'Chartbook'
    Tools_dir = project_root / 'Tools'
    assets_dir = Tools_dir / 'assets'
    user_chartbook_dir = Chartbook_dir  # In standalone mode, same as Chartbook_dir for consistent API

