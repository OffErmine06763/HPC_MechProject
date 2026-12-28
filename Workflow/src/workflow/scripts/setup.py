"""Initial setup of the project"""

import logging
from pathlib import Path
import ccx2paraview

from workflow.environment import environment
from workflow.utils.commands import run_command
from workflow.utils.utils import setup_logging


def fix_ccx2paraview_source():
    """
    Fix for ccx2paraview source code.
    The eigenvalues are expected to be real, but np returns complex type, which cannot be sorted.
    """
    logger = logging.getLogger(__name__)

    package_dir = Path(ccx2paraview.__file__).parent
    source_file = package_dir / "common.py"

    original = "eigenvalues = sorted(np.linalg.eigvals(tensor).tolist())"
    fixed    = "eigenvalues = sorted([e.real for e in np.linalg.eigvalsh(tensor).tolist()]) # CUSTOM FIX"

    source = source_file.read_text()

    if fixed in source:
        logger.info("ccx2paraview is already patched.")
        return
    if original not in source:
        raise RuntimeError(f"Could not find problematic line in {source_file}")

    source_file.write_text(source.replace(original, fixed))
    logger.info(f"Successfully patched ccx2paraview")


def main():
    environment.initialize()
    log = Path("logs/setup")

    setup_logging(True)
    logger = logging.getLogger(__name__)

    # setup fluid sim
    command = environment.fluid_dir / "Allsetup"
    command = str(command)
    return_code = run_command(command, redirect=log, redirect_mode="append")
    if return_code != 0:
        logger.error(f"Fluid sim setup failed with exit code {return_code}, see {log}")
        exit(1)
    logger.info("Fluid simulation initialized!")

    fix_ccx2paraview_source()

    logger.info("Setup completed!")
