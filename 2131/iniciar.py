"""Start the archived IDA refinement workflow for archetype 2131."""
from pathlib import Path
from runpy import run_path


if __name__ == '__main__':
    run_path(str(Path(__file__).with_name('ida10.py')), run_name='__main__')
