"""
Export retrieval system for accessing analysis outputs.

Provides easy access to the most recent version of files saved by AnalysisSession,
regardless of timestamp. Works in both standalone and package modes.
"""

from pathlib import Path
from .path_management import Output_dir


class Exports:
    """
    Retrieve files from analysis output directories.

    Searches across all analyses to find files by name,
    returning the most recent version.
    """

    def __init__(self, output_dir=None):
        self.output_dir = Path(output_dir) if output_dir else Output_dir

    def get(self, filename: str) -> Path:
        """
        Get path to most recent version of a file by name.

        Searches all analysis folders for the filename and returns
        the path to the most recently modified match.

        Args:
            filename: Name of the file (e.g., "ppi_top5_timeseries.png")

        Returns:
            Path to the file

        Raises:
            FileNotFoundError: If file not found in any analysis
        """
        matches = []

        if not self.output_dir.exists():
            raise FileNotFoundError(f"Output directory does not exist: {self.output_dir}")

        for analysis_dir in self.output_dir.iterdir():
            if not analysis_dir.is_dir() or analysis_dir.name.startswith('_'):
                continue

            # Find latest timestamped folder
            timestamped = [d for d in analysis_dir.iterdir() if d.is_dir()]
            if not timestamped:
                continue
            latest = max(timestamped, key=lambda p: p.stat().st_mtime)

            file_path = latest / filename
            if file_path.exists():
                matches.append(file_path)

        if not matches:
            raise FileNotFoundError(f"No file '{filename}' found in any analysis")

        # Return most recent if multiple matches
        return max(matches, key=lambda p: p.stat().st_mtime)

    def list_analyses(self) -> list[str]:
        """List all available analysis names."""
        if not self.output_dir.exists():
            return []
        return [d.name for d in self.output_dir.iterdir()
                if d.is_dir() and not d.name.startswith('_')]

    def list_files(self, analysis_name: str) -> list[str]:
        """List all files in the latest run of an analysis."""
        analysis_dir = self.output_dir / analysis_name
        if not analysis_dir.exists():
            raise FileNotFoundError(f"No analysis named '{analysis_name}'")

        timestamped = [d for d in analysis_dir.iterdir() if d.is_dir()]
        if not timestamped:
            return []
        latest = max(timestamped, key=lambda p: p.stat().st_mtime)
        return [f.name for f in latest.iterdir() if f.is_file()]


# Pre-configured instance for standalone use
exports = Exports()
