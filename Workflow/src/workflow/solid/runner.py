import subprocess
import logging
import shutil
from pathlib import Path

from workflow.environment import environment
from workflow.utils.commands import run_command
from workflow.utils.utils import delete_dir_content


def run_solid_simulation(run_output_dir: Path):
    logger = logging.getLogger(__name__)

    _run_simulation(run_output_dir)
    _move_results(run_output_dir)
    
    logger.info("Solid simulation completed successfully")
    

def clean_solid_simulation():
    delete_dir_content(environment.solid_dir / "data")


def _run_simulation(run_output_dir: Path):
    logger = logging.getLogger(__name__)

    log_directory = run_output_dir / "logs"
    log_directory.mkdir(parents=True, exist_ok=True)

    commands: list[tuple[str, str]] = [
        ("calculix"    , "cd data && ccx -i building"),
        ("ccx2paraview", "cd data && ccx2paraview building.frd vtu"),
    ]

    for command_name, command in commands:
        logger.info("Running %s (log: %s)", command_name, f"log.{command_name}")
        _run_command(command, environment.solid_dir, log_directory / f"log.{command_name}")


def _move_results(output_dir: Path):
    logger = logging.getLogger(__name__)
    
    src_dir = environment.solid_dir / "data"
    dst_dir = output_dir / "results"
    dst_dir.mkdir(parents=True, exist_ok=True)

    for file in src_dir.iterdir():
        if file.is_file() and file.name not in ["building.inp", "loads.inp"]:
            shutil.move(str(file), str(dst_dir / file.name))

    logger.info("Solid simulation outputs moved")


def _run_command(command: str, case_directory: Path, log_file: Path) -> None:
    """Run a command and raise when it returns a non-zero status."""

    return_code = run_command(command, log_file, working_directory=case_directory)
    if return_code != 0:
        logger = logging.getLogger(__name__)
        logger.error("Command failed with exit code %d; see %s", return_code, log_file)
        raise subprocess.CalledProcessError(return_code, command)
