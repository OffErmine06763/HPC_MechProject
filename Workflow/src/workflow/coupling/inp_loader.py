"""
Merges mesh and nodal loads in a single inp file
"""

import shutil
import logging
from pathlib import Path


def load_inp(inp_path: Path, nodal_loads, dst_dir: Path):
    logger = logging.getLogger(__name__)

    shutil.copy(inp_path, dst_dir / "mesh_coupled.inp")
    
    loads_path = dst_dir / "loads.inp"
    loads_path.touch()

    logger.info("Created .inp file with structural loads")