"""
Greenmantle Data Science Template Package

A comprehensive data science pipeline template that supports both standalone execution
and importable package usage.

Key Features:
- Standardized 3-phase pipeline structure (Data Collection, Processing, Analysis)
- Timestamped output management
- Cached API clients for efficient data retrieval
- Quarto-based chartbook generation
- Robust path management and logging

Usage as a package:
    from greenmantle_datascience_template import GreenmantlePipeline

    # Initialize pipeline (output directory required)
    pipeline = GreenmantlePipeline(output_dir="/path/to/your/analysis/outputs")

    # Run the example BLS PPI analysis pipeline
    pipeline.run_example_pipeline()

    # Generate a chartbook report
    pipeline.generate_chartbook()

    # Get help
    pipeline.help()

Usage as standalone:
    python main.py
"""

# Dynamic import - automatically detects the pipeline class name
import ast
from pathlib import Path

# Parse pipeline.py to find the class name
pipeline_file = Path(__file__).parent / "pipeline.py"
with open(pipeline_file, 'r') as f:
    tree = ast.parse(f.read())

# Find the first (and should be only) class definition
pipeline_class_name = next(node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef))

# Dynamic import using exec and f-string
exec(f"from .pipeline import {pipeline_class_name}")
globals()[pipeline_class_name] = locals()[pipeline_class_name]

__version__ = "0.1.0"
__author__ = "Greenmantle"

def help():
    """Show help for the Greenmantle Data Science Template package."""
    help_text = f"""
=== Greenmantle Data Science Template ===

Quick Start:
------------
    from greenmantle_datascience_template import {pipeline_class_name}

    pipeline = {pipeline_class_name}()
    pipeline.help()  # Show detailed options
    pipeline.run_pipeline()

Available Classes:
------------------
• {pipeline_class_name}: Main pipeline orchestrator

For detailed help on any class:
    pipeline = {pipeline_class_name}()
    pipeline.help()
    """
    print(help_text)

__all__ = [
    pipeline_class_name,  # Uses the dynamically detected class name
    'help'
]