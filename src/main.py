# main.py - Entry point for the entire program
# Entry point - where your program starts running
# Your entry point script runs the program and imports / fetches stuff from src

# PASSMAN_NEA/
#   |-- .venv/          # Your virtual environment (keep all environment files here)
#   |-- demo_samples/   # Demo code as a guide
#   |-- icons_for_gui/  # Image files used by files in qt_uic6/
#   |-- src/            # This contains UI and Logic Files
#   |-- main.py         # Your entry point script that runs the program and imports content from src


if __name__ == "__main__":
    # Execution block for the welcome screen
    from Stable_load_welcome import run
    run()
