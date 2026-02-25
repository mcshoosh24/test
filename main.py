"""
Data Science Pipeline Template

Main entry point for running various data analysis pipelines.
Now uses the GreenmantlePipeline class for clean, maintainable code.
"""

from pathlib import Path
import sys

# Standalone mode only - package users import GreenmantlePipeline directly #EDIT
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
from pipeline import GreenmantlePipeline #EDIT


def show_pipeline_menu():
    """Display available pipeline options."""
    print("\n" + "=" * 60)
    print("DATA SCIENCE ANALYSIS PIPELINES")
    print("=" * 60)
    print("Available Analysis Options:")
    print("1. Example Pipeline (BLS PPI Analysis)") #EDIT
    print("2. Generate Chartbook (runs pipeline first)")
    print("3. Generate Chartbook Only (don't run pipeline)")
    print("0. Exit")
    print("-" * 60)


def get_user_choice():
    """Get and validate user menu choice."""
    while True:
        try:
            choice = input("Please select an option (0-3): ").strip()
            if choice in ['0', '1', '2', '3']:
                return choice
            else:
                print("Invalid choice. Please enter 0, 1, 2, or 3.")
        except KeyboardInterrupt:
            print("\n\nExiting...")
            return '0'
        except EOFError:
            print("\n\nExiting...")
            return '0'


def main():
    """
    Main entry point for the data science pipeline system.

    Provides an interactive menu for selecting different pipeline types.
    Now uses the GreenmantlePipeline class for all operations.
    """

    # Ensure we're in the correct directory
    project_root = Path(__file__).parent
    if project_root != Path.cwd():
        import os
        os.chdir(project_root)

    # Initialize the pipeline to use the template's existing directory structure
    pipeline = GreenmantlePipeline(output_dir=project_root) #EDIT

    print("Welcome to the Greenmantle Data Science Pipeline") #EDIT

    while True:
        show_pipeline_menu()
        choice = get_user_choice()

        if choice == '0':
            print("\nGoodbye!")
            return 0

        elif choice == '1':
            print("\nRunning Example Pipeline...") #EDIT
            try:
                success = pipeline.run_pipeline()
                if success:
                    print("\nExample pipeline completed successfully!") #EDIT
                else:
                    print("\nExample pipeline failed. Check error messages above.") #EDIT
            except Exception as e:
                print(f"\nExample pipeline failed with error: {str(e)}")
                success = False

        elif choice == '2':
            print("\nGenerating Chartbook (running pipeline first)...")
            try:
                pdf_path = pipeline.generate_chartbook(qmd_filename="example_chartbook.qmd", run_pipeline=True) #EDIT 
                print(f"\nChartbook generated successfully!")
                print(f"PDF saved to: {pdf_path}")
            except Exception as e:
                print(f"\nChartbook generation failed with error: {str(e)}")
                success = False

        elif choice == '3':
            print("\nGenerating Chartbook Only (using existing data)...")
            try:
                pdf_path = pipeline.generate_chartbook(qmd_filename="example_chartbook.qmd", run_pipeline=False) #EDIT 
                print(f"\nChartbook generated successfully!")
                print(f"PDF saved to: {pdf_path}")
            except Exception as e:
                print(f"\nChartbook generation failed with error: {str(e)}")
                success = False

        # Ask if user wants to run another pipeline
        while True:
            continue_choice = input("\nWould you like to run another analysis? (y/n): ").strip().lower()
            if continue_choice in ['y', 'yes']:
                break
            elif continue_choice in ['n', 'no']:
                print("\nGoodbye!")
                return 0 if 'success' in locals() and success else 1
            else:
                print("Please enter 'y' for yes or 'n' for no.")


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)