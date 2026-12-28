import logging
import shutil
import yaml
from pathlib import Path
from typing import Literal

from workflow.fluid.setup import prepare_case
from workflow.solid.setup import prepare_solid_simulation
from workflow.fluid.runner import run_fluid_simulation, clean_fluid_simulation
from workflow.solid.runner import run_solid_simulation, clean_solid_simulation
from workflow.coupling.mapping import map_forces
from workflow.coupling.inp_loader import load_inp
from workflow.config.config import WorkflowConfig, FluidConfig, SolidConfig, ExecutionConfig, InfoConfig
from workflow.environment import environment


Stage = Literal["fluid", "coupling", "solid", "postprocessing"]
STAGES: list[Stage] = ["fluid", "coupling", "solid", "postprocessing"]

class ExecutionInfo(InfoConfig):
    model_config = {"frozen": False}
    stage: Literal["not-run", Stage, "done"]


def fluid_pipeline(fluid_config: FluidConfig, execution_config: ExecutionConfig):
    fluid_output_directory = get_stage_output_dir("fluid")
    fluid_output_directory.mkdir(parents=True, exist_ok=True)

    clean_fluid_simulation()
    prepare_case(fluid_config, execution_config)
    run_fluid_simulation(execution_config, fluid_output_directory)
    clean_fluid_simulation()


def coupling_pipeline(fluid_config: FluidConfig, solid_config: SolidConfig):
    fluid_output_directory = get_stage_output_dir("fluid")
    loads_dir = fluid_output_directory / "loads"
    inp_path = environment.workflow_dir / "geometry/meshes" / f"{solid_config.mesh}.inp"

    coupling_output_directory = get_stage_output_dir("coupling")
    coupling_output_directory.mkdir(parents=True, exist_ok=True)

    mapped_loads = map_forces(inp_path, loads_dir)
    load_inp(inp_path, mapped_loads, coupling_output_directory)


def solid_pipeline(config: SolidConfig):
    solid_output_directory = get_stage_output_dir("solid")
    solid_output_directory.mkdir(parents=True, exist_ok=True)
    coupling_output_directory = get_stage_output_dir("coupling")
    
    clean_solid_simulation()
    prepare_solid_simulation(coupling_output_directory)
    run_solid_simulation(solid_output_directory)
    clean_solid_simulation()


def postprocessing_pipeline():
    pass


def cleanup_pipeline():
    pass


def run_pipeline(config: WorkflowConfig, stage: Literal[Stage, "all"] = "all"):
    """
    Execute the workflow stages (or only the requested one).
    """

    logger = logging.getLogger(__name__)

    # simulation progress, loaded from past executions if available
    state = load_sim_progress(config)
    write_sim_progress(state)

    # identify stages to run and dependencies
    requested_stages = STAGES if stage == "all" else STAGES[STAGES.index(stage):STAGES.index(stage) + 1]
    if not can_run(requested_stages[0], state):
        first_stage_index = STAGES.index(requested_stages[0])
        logger.error(f"Cannot execute '{stage}': previous stage '{STAGES[first_stage_index - 1]}' has not been completed.")
        return
    clean_following_stages(requested_stages[0])

    current_stage_i = 0


    if current_stage_i < len(requested_stages) and requested_stages[current_stage_i] == "fluid":
        logger.info("Fluid simulation...")
        fluid_pipeline(config.fluid, config.sim.execution)
        logger.info("Fluid simulation... done!")

        state.stage = "fluid"
        write_sim_progress(state)
        current_stage_i += 1


    if current_stage_i < len(requested_stages) and requested_stages[current_stage_i] == "coupling":
        logger.info("Coupling...")
        coupling_pipeline(config.fluid, config.solid)
        logger.info("Coupling... done!")

        state.stage = "coupling"
        write_sim_progress(state)
        current_stage_i += 1


    if current_stage_i < len(requested_stages) and requested_stages[current_stage_i] == "solid":
        logger.info("Solid simulation...")
        solid_pipeline(config.solid)
        logger.info("Solid simulation... done!")

        state.stage = "solid"
        write_sim_progress(state)
        current_stage_i += 1


    if current_stage_i < len(requested_stages) and requested_stages[current_stage_i] == "postprocessing":
        logger.info("Postprocessing...")
        postprocessing_pipeline()
        logger.info("Postprocessing... done!")

        state.stage = "postprocessing"
        write_sim_progress(state)
        current_stage_i += 1


        logger.info("Final cleanup...")
        cleanup_pipeline()
        logger.info("Final cleanup... done!")

        state.stage = "done"
        write_sim_progress(state)




def write_sim_progress(info: ExecutionInfo):
    with open(environment.output_dir / "info.yaml", "w") as f:
        yaml.safe_dump(info.model_dump(), f, sort_keys=False, allow_unicode=True)

def load_sim_progress(config: WorkflowConfig) -> ExecutionInfo:
    info_file = environment.output_dir / "info.yaml"
    if not info_file.exists():
        return ExecutionInfo(name=config.sim.info.name, description=config.sim.info.description, stage="not-run")

    with open(info_file) as f:
        data = yaml.safe_load(f)
    return ExecutionInfo(**data)


def clean_following_stages(stage: Stage):
    """Delete outputs belonging to all stages after (and including) the given stage."""

    index = STAGES.index(stage)
    for following_stage in STAGES[index:]:
        stage_dir = get_stage_output_dir(following_stage)
        if stage_dir.exists():
            shutil.rmtree(stage_dir)

def can_run(stage: Stage, state: ExecutionInfo) -> bool:
    first_stage_index = STAGES.index(stage)
    if first_stage_index > 0:
        if state.stage == "done":
            previous_stage_index = len(STAGES)
        else:
            previous_stage_index = STAGES.index(state.stage) if state.stage != "not-run" else -1

        if previous_stage_index < first_stage_index - 1:
            return False
    return True

def get_stage_output_dir(stage: Stage) -> Path:
    return environment.output_dir / stage