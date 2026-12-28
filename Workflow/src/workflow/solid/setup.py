import shutil
from pathlib import Path

from workflow.environment import environment


def prepare_solid_simulation(loaded_inp_dir: Path):
    dst = environment.solid_dir / "data"
    dst.mkdir(exist_ok=True, parents=True)
    shutil.copy(loaded_inp_dir / "mesh_coupled.inp", dst / "building.inp")
    shutil.copy(loaded_inp_dir / "loads.inp"       , dst / "loads.inp")
