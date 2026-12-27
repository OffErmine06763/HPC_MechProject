from pathlib import Path

from workflow.environment import environment
from workflow.utils.utils import delete_dir_content


def run_solid_simulation(solid_output_directory: Path):
    pass


def clean_solid_simulation():
    delete_dir_content(environment.solid_dir / "data")