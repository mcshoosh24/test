"""
Greenmantle Data Science Pipeline

Main pipeline orchestrator that provides a clean API for running data science workflows.
Uses dynamic script execution (like current main.py) with commented alternatives for granular control.
"""

from pathlib import Path
import subprocess
import os
import importlib
import importlib.util
import shutil
from datetime import datetime
from typing import Optional, Union


class GreenmantlePipeline: #EDIT
    """
    Main pipeline orchestrator for data science workflow.

    Provides a public API for running analysis pipelines.
    """

    def __init__(self, output_dir: Optional[Union[str, Path]] = None):
        """
        Initialize the pipeline.
        When run as a package in another project the initialization:
            1. Detects whether it is being run as a package or a standalone analysis. 
               This is accomplished by attemping to import the class. This will fail if it
               is not a package and sets _is_package_mode = False. 
            2. Creates output, data, and chartbook directories to place the analysis into.
               The default location is a folder named [classname]_output on the same level
               that the function was run. that can be modified with the output_dir param. 
            3. Copies the data that is contained in the /Data/meta directory from the source
               project to the newly created Data folder so it is accessible when run as a package. 

        Args:
            output_dir (str, optional): Output directory for analysis results.
                                      If not specified, defaults to '{ClassName}_output'.
        """
        #When using this project as a package, the user has the option to specifiy the output_dir
        #if no directory is given, then the name of the class + _output is used by default
        if output_dir is None:
            output_dir = f"{self.__class__.__name__}_output"

        self.project_root = Path(__file__).parent
        self.output_dir = Path(output_dir)

        # Detect if we're running as an installed package vs standalone
        try:
            # Get the package name and try to import it - dynamic version of "import greenmantle_datascience_template"
            self._package_name = __name__.split('.')[0]
            # If __name__ is just the module name (like "pipeline"), we're in standalone mode
            # Real packages will have names like "mypackage.pipeline" where the package part exists
            if '.' not in __name__ or self._package_name in ["__main__", "pipeline"]:
                raise ImportError("Running in standalone mode")
            importlib.import_module(self._package_name)
            self._is_package_mode = True
            # If a package, set environment variable so that path_management.py
            # uses the appropriate locations do download and locate data and analysis.
            os.environ['GREENMANTLE_BASE_DIR'] = str(self.output_dir)
        except ImportError:
            # We're in standalone mode
            self._is_package_mode = False
            self._package_name = None

        # Now import Tools after setting the environment variable
        # Dual import pattern for standalone and package modes
        if self._is_package_mode:
            # Package mode
            tools = importlib.import_module(f"{self._package_name}.Tools")
            get_logger = tools.get_logger
            Exports = tools.Exports
        else:
            # Standalone mode
            import sys
            sys.path.insert(0, str(self.project_root))
            from Tools import get_logger, Exports

        self.logger = get_logger(__name__)
        self._Exports = Exports  # Store for later use
        self.logger.info(f"Using output directory: {self.output_dir}")

        # Create all standard directories
        self._setup_directories()

        # Initialize exports for retrieving analysis outputs
        self.exports = self._Exports()

        # Copy meta data to user's directory (package mode only)
        self._setup_meta_data()

    # =====================================================================================
    # CUSTOMIZATION SECTION - EDIT THESE LISTS
    # =====================================================================================
    # Add/remove script names from these lists to customize your pipeline

    # Scripts to run during API collection phase (APICalls/ directory)
    API_SCRIPTS = [
        "example_bls.py", #EDIT
    ]

    # Scripts to run during data processing phase (DataProcessing/ directory)
    PROCESSING_SCRIPTS = [
        "process_bls_ppi.py", #EDIT
    ]

    # Scripts to run during analysis phase (Analysis/ directory)
    ANALYSIS_SCRIPTS = [
        "ppi_increase_analysis.py", #EDIT
    ]


    # =====================================================================================
    # STATIC INFRASTRUCTURE METHODS - NO EDITS NEEDED
    # =====================================================================================
    # The methods below provide core pipeline functionality and typically don't need
    # to be modified when adapting this template for different analyses.

    def run_pipeline(self) -> bool:
        """
        Run the analysis pipeline. APICalls -> DataProcessing -> Analysis

        Executes the full pipeline by calling the main function for each script.

        Returns:
            bool: True if pipeline completed successfully
        """

        self.logger.info("=" * 80)
        self.logger.info(f"{self.__class__.__name__} PIPELINE")
        self.logger.info("=" * 80)
        self.logger.info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        try:
            # Phase 1: Data Collection
            self.logger.info("Step 1: Data Collection")
            self.logger.info("-" * 40)
            self._run_api_collection()

            # Phase 2: Data Processing
            self.logger.info("Step 2: Data Processing")
            self.logger.info("-" * 40)
            self._run_data_processing()

            # Phase 3: Analysis
            self.logger.info("Step 3: Analysis and Visualization")
            self.logger.info("-" * 40)
            self._run_analysis()

            self.logger.info("=" * 80)
            self.logger.info(f"{self.__class__.__name__} PIPELINE COMPLEATED SUCCESSFULLY")
            self.logger.info("=" * 80)
            self.logger.info(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            self.logger.info("Output files saved to:")
            self.logger.info(f"  • Data and analysis outputs: {self.output_dir}")

            return True

        except Exception as e:
            self.logger.error("=" * 80)
            self.logger.error("PIPELINE FAILED")
            self.logger.error("=" * 80)
            self.logger.error(f"Error: {str(e)}")
            self.logger.error(f"Failed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            raise

    def generate_chartbook(self, qmd_filename: str, run_pipeline: bool = True, output_path: Optional[Union[str, Path]] = None) -> Path:
        """
        Generate a PDF chartbook report.

        Args:
            qmd_filename (str): Name of the .qmd file to render (required).
            run_pipeline (bool): Whether to run the analysis pipeline first.
                               If False, uses existing processed data.
            output_path (str, optional): Custom path for PDF output.
                                       If None, saves to user's Chartbook/ directory (package mode)
                                       or template's Chartbook/ directory (standalone mode).

        Returns:
            Path: Path to the generated PDF file
        """
        self.logger.info("=" * 80)
        self.logger.info("GENERATING CHARTBOOK")
        self.logger.info("=" * 80)
        self.logger.info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        try:
            # Optionally run the pipeline first
            if run_pipeline:
                self.logger.info("Running analysis pipeline first...")
                self.run_pipeline()
                self.logger.info("Analysis pipeline completed.")

            # Quarto will run the chartbook analysis itself when importing modules
            self.logger.info("Generating PDF...")

            #Copy template files to user directory (package mode) or use template directly (standalone)
            if self._is_package_mode:
                # Package mode: Copy template files to user directory and run from there
                self._copy_package_files("Chartbook", self.user_chartbook_dir, "chartbook template")
                chartbook_dir = self.user_chartbook_dir
                self.logger.info("Running Quarto...")
            else:
                # Standalone mode: Use template directory directly
                chartbook_dir = self.chartbook_dir
                self.logger.info("Running Quarto...")

            # Validate that the QMD file exists in the chartbook directory
            qmd_path = chartbook_dir / qmd_filename
            if not qmd_path.exists():
                raise FileNotFoundError(f"Quarto file not found: {qmd_path}")

            # Set up environment for subprocess - inherits PATH and other necessary variables
            env = os.environ.copy()

            # Ensure GREENMANTLE_BASE_DIR is an absolute path for subprocess
            if self._is_package_mode and 'GREENMANTLE_BASE_DIR' in env:
                base_dir = Path(env['GREENMANTLE_BASE_DIR'])
                if not base_dir.is_absolute():
                    # Convert relative path to absolute path from current working directory
                    absolute_base_dir = Path.cwd() / base_dir
                    env['GREENMANTLE_BASE_DIR'] = str(absolute_base_dir)
                    self.logger.info(f"Converted GREENMANTLE_BASE_DIR to absolute path: {absolute_base_dir}")

            # Run Quarto from the appropriate chartbook directory
            self.logger.info(f"Rendering Quarto notebook '{qmd_filename}' to PDF...")
            result = subprocess.run([
                "uv", "run", "quarto", "render", qmd_filename, "--to", "pdf"
            ], capture_output=True, text=True, cwd=chartbook_dir, env=env)

            if result.returncode == 0:
                # Generate PDF filename from QMD filename
                pdf_filename = qmd_filename.replace('.qmd', '.pdf')
                pdf_path = chartbook_dir / pdf_filename

                # Move to custom output path if specified
                if output_path:
                    custom_path = Path(output_path)
                    custom_path.parent.mkdir(parents=True, exist_ok=True)
                    pdf_path.rename(custom_path)
                    pdf_path = custom_path

                self.logger.info("=" * 80)
                self.logger.info("CHARTBOOK GENERATION COMPLETED SUCCESSFULLY")
                self.logger.info("=" * 80)
                self.logger.info(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                self.logger.info(f"PDF report generated: {pdf_path}")

                return pdf_path
            else:
                self.logger.error("Quarto rendering failed:")
                self.logger.error(result.stderr)
                raise RuntimeError(f"Quarto rendering failed: {result.stderr}")

        except Exception as e:
            self.logger.error("=" * 80)
            self.logger.error("CHARTBOOK GENERATION FAILED")
            self.logger.error("=" * 80)
            self.logger.error(f"Error: {str(e)}")
            self.logger.error(f"Failed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            raise


    def _run_api_collection(self):
        """Run all scripts listed in API_SCRIPTS from the APICalls/ directory."""
        self._run_scripts_from_directory(self.API_SCRIPTS, "APICalls")

    def _run_data_processing(self):
        """Run all scripts listed in PROCESSING_SCRIPTS from the DataProcessing/ directory."""
        self._run_scripts_from_directory(self.PROCESSING_SCRIPTS, "DataProcessing")

    def _run_analysis(self):
        """Run all scripts listed in ANALYSIS_SCRIPTS from the Analysis/ directory."""
        self._run_scripts_from_directory(self.ANALYSIS_SCRIPTS, "Analysis")


    def _setup_meta_data(self):
        """Copy meta data from package to user's directory (package mode only)."""
        if self._is_package_mode:
            try:
                # Import the path variables (now available after Tools import)
                tools = importlib.import_module(f"{self._package_name}.Tools")
                meta_data_dir = tools.meta_data_dir
                self._copy_package_files("Data/meta", meta_data_dir, "meta data")
            except ImportError:
                # Fallback for standalone mode
                return

    def _setup_directories(self):
        """Create standard directories that the pipeline will need."""
        # Import the path variables (now available after Tools import)
        if self._is_package_mode:
            tools = importlib.import_module(f"{self._package_name}.Tools")
            data_dir = tools.data_dir
            raw_data_dir = tools.raw_data_dir
            processed_data_dir = tools.processed_data_dir
            meta_data_dir = tools.meta_data_dir
            Output_dir = tools.Output_dir
            Analysis_dir = tools.Analysis_dir
            Chartbook_dir = tools.Chartbook_dir
            user_chartbook_dir = tools.user_chartbook_dir
        else:
            from Tools import data_dir, raw_data_dir, processed_data_dir, meta_data_dir, Output_dir, Analysis_dir, Chartbook_dir, user_chartbook_dir

        # Create all standard directories
        directories_to_create = [
            data_dir,
            raw_data_dir,
            processed_data_dir,
            meta_data_dir,
            Output_dir
        ]

        # Add user chartbook directory only in package mode
        if self._is_package_mode:
            directories_to_create.append(user_chartbook_dir)

        for directory in directories_to_create:
            directory.mkdir(parents=True, exist_ok=True)

        # Store Analysis_dir and Chartbook_dir for use in other methods
        self.analysis_dir = Analysis_dir
        self.chartbook_dir = Chartbook_dir
        # Store user_chartbook_dir (package mode: user's dir, standalone mode: same as Chartbook_dir)
        self.user_chartbook_dir = user_chartbook_dir

        # Warn user about gitignore for data and output directories (package mode only)
        if self._is_package_mode:
            self.logger.warning("New directories have been created and should be added to .gitignore")
            relative_data_path = data_dir.relative_to(Path.cwd()) if data_dir.is_relative_to(Path.cwd()) else data_dir
            relative_output_path = Output_dir.relative_to(Path.cwd()) if Output_dir.is_relative_to(Path.cwd()) else Output_dir
            self.logger.warning(f"Recommended .gitignore entries:")
            self.logger.warning(f"  {relative_data_path}/")
            self.logger.warning(f"  {relative_output_path}/")

    def _copy_package_files(self, source_subdir: str, dest_dir: Path, description: str) -> None:
        """
        Copy files from package directory to user's directory (package mode only).

        Args:
            source_subdir: Subdirectory within package (e.g., "Data/meta", "Chartbook")
            dest_dir: Destination directory path
            description: Description for logging (e.g., "meta data", "chartbook template")
        """
        if not self._is_package_mode:
            return  # Nothing to copy in standalone mode

        # Source: files from the installed package
        source_dir = Path(__file__).parent / source_subdir

        if not source_dir.exists():
            self.logger.warning(f"Package {description} directory not found: {source_dir}")
            return

        self.logger.info(f"Copying {description} files to user directory...")

        # Ensure destination directory exists
        dest_dir.mkdir(parents=True, exist_ok=True)

        # Copy all files and directories (always overwrite existing)
        for item in source_dir.iterdir():
            dest_path = dest_dir / item.name

            if item.is_file():
                shutil.copy2(item, dest_path)
                self.logger.info(f"Copied {description} file: {item.name}")
            elif item.is_dir():
                if dest_path.exists():
                    shutil.rmtree(dest_path)
                shutil.copytree(item, dest_path)
                self.logger.info(f"Copied {description} directory: {item.name}")

        self.logger.info(f"{description.title()} files copied to: {dest_dir}")

    def _run_scripts_from_directory(self, script_list, directory_name, use_absolute_path=False):
        """
        Execute scripts from the specified list and directory.

        Args:
            script_list: List of script names to execute
            directory_name: Directory name (e.g., "APICalls") or absolute path
            use_absolute_path: If True, treat directory_name as absolute path
        """
        if use_absolute_path:
            script_dir = Path(directory_name)
        else:
            script_dir = self.project_root / directory_name

        for item in script_list:
            if isinstance(item, str):
                # Simple script execution
                script_name = item
                if not script_name.endswith('.py'):
                    script_name += '.py'

                script_path = script_dir / script_name
                self.logger.info(f"Running script: {script_name}")

                # Create module spec and execute
                module_name = script_name.replace('.py', '')
                spec = importlib.util.spec_from_file_location(module_name, script_path)
                if spec is None or spec.loader is None:
                    raise ImportError(f"Cannot load module from {script_path}")
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                # Call main() function if it exists
                if hasattr(module, 'main'):
                    module.main()
                else:
                    self.logger.warning(f"No main() function found in {script_name}")


        self.logger.info(f"Completed all scripts in {directory_name}")

    def help(self):
        """Display help information for available methods."""
        mode = "Package Mode" if self._is_package_mode else "Standalone Mode"
        help_text = f"""
=== Greenmantle Data Science Pipeline === #EDIT
Current Mode: {mode}
Output Directory: {self.output_dir}

Available Methods:
------------------

🔹 run_pipeline()
   Run the complete data analysis pipeline
   Executes the full 3-phase pipeline:
   • Data collection (APICalls/)
   • Data processing (DataProcessing/)
   • Analysis and visualization (Analysis/)

🔹 generate_chartbook(run_pipeline=True, output_path=None, qmd_filename="example_chartbook.qmd")
   Generate a PDF chartbook report
   • run_pipeline=True: Runs analysis first, then generates report
   • run_pipeline=False: Uses existing data to generate report
   • output_path: Custom path for PDF output
   • qmd_filename: Name of the .qmd file to render (supports multiple templates)

🔹 help()
   Display this help message

Directory Structure:
-------------------
{self.output_dir}/
├── Data/           # Raw and processed data
├── Output/         # Analysis results
└── Chartbook/      # PDF reports and templates (package mode)

Examples:
---------
    # Initialize pipeline
    pipeline = GreenmantlePipeline()

    # Custom output directory
    pipeline = GreenmantlePipeline(output_dir="my_analysis")

    # Run full analysis
    pipeline.run_pipeline()

    # Generate default chartbook
    pipeline.generate_chartbook()

    # Generate custom chartbook
    pipeline.generate_chartbook(qmd_filename="monthly_report.qmd")

    # Generate without running pipeline (use existing data)
    pipeline.generate_chartbook(run_pipeline=False)
        """
        print(help_text)