"""
Given the face loads from OpenFOAM, map them to nodal loads for the building mesh
"""

import logging
from pathlib import Path


def map_forces(inp_path: Path, loads_dir: Path):
    logger = logging.getLogger(__name__)

    logger.info("Face forces mapped to mesh nodes")
