"""
Test module for AeroMAPS process.

This module tests the AeroMAPSProcess class functionality and that all model
groups can be instantiated and run without errors.
"""

import typing
from pathlib import Path

from gemseo.mda.mda_chain import MDAChain_Settings
import pytest

from aeromaps import create_process
from aeromaps.core.process import AeroMAPSProcess
from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration
from aeromaps.process_configuration.process_configuration import AeroMAPSProcessConfiguration
from aeromaps.process_configuration.process_models_configuration import ProcessModelsConfiguration
from aeromaps.utils.yaml import read_yaml_file

CONFIG_DIR = Path(__file__).parent.parent / "tested_configs"

DEFAULT_CONFIG_FILE = Path(__file__).parents[2] / "resources" / "data" / "config.yaml"

BASIC_FULL_CONFIG_FILE = CONFIG_DIR / "config_basic_full.yaml"

MERGED_BASIC_FULL_CONFIG = {
    "data": {
        "inputs": {
            "csv_data_information_file": "./data_information.csv",
            "json_inputs_file": "./parameters.json",
            "partitioning_data_file": "./partitioning_inputs.json",
        },
        "outputs": {"json_outputs_file": "./outputs.json", "excel_outputs_file": "./data.xlsx"},
    },
    "models": {
        "climate": {"climate_model_data_file": "default"},
        "markets": {"markets_data_file": "./default_markets/markets.yaml"},
        "fleet": {
            "aircraft_inventory_model_data_file": "./default_fleet/aircraft_inventory.yaml",
            "fleet_model_data_file": "./default_fleet/fleet.yaml",
        },
        "fleet_push": {
            "classification_data_file": "./default_fleet_push/default_aircraft_classification.yaml",
            "market_param_data_file": "./default_fleet_push/default_market_param.yaml",
            "in_production_inventory_file": "./default_fleet_push/default_in_production_aircraft_inventory.yaml",
            "new_aircraft_inventory_file": "./default_fleet_push/default_new_aircraft_inventory.yaml",
            "aircraft_parameters_file": "../../utils/calibration_notebooks/fleet_calibrated_inputs_processed_here/aircraft_type_key_parameters.xlsx",
            "fleet_snapshot_file": "../../utils/calibration_notebooks/fleet_calibrated_inputs_processed_here/agg_fleet_end_2024.xlsx",
        },
        "energy": {
            "energy_carriers_model_data_file": "default",
            "resources_model_data_file": "default",
            "processes_model_data_file": "default",
        },
        "operations": {"operations_model_data_file": "./default_operations/operations_data.yaml"},
        "offsets": {"offsets_model_data_file": "./default_offsets/offsets_data.yaml"},
        "life_cycle_assessment": {"lca_model_data_file": "default", "split_by": "phase"},
        "standards": [
            "models_traffic",
            "models_efficiency_top_down",
            "models_energy_without_fuel_effect",
            "models_offset",
            "models_emissions",
            "models_sustainability",
            "models_energy_cost",
            "models_operation_cost_top_down",
        ],
    },
}


def get_tested_config_files():
    """Get paths for all configuration files in tested_configs, plus None."""
    config_paths = list(CONFIG_DIR.glob("*.yaml"))
    config_paths.append(None)
    return config_paths


# TODO: expand tests for None and relative path cases
# The case for None is particular because the default config in resources is
# broken (missing inputs), so skipping for now.
# Also, sustainability models always require a climate simulation, so they were
# removed from the basic analysis to run faster.

CONFIGS_TO_TEST = get_tested_config_files()


@pytest.mark.parametrize("config_file", CONFIGS_TO_TEST)
def test_initialization(config_file):
    """Test that the process can be created with default configuration."""
    proc = create_process(configuration_file=config_file)
    assert proc is not None
    # When no config file is provided, configuration_file should be None
    assert proc.models is not None
    assert proc.data is not None
    # assert os.path.exists(proc.configuration_file)


@pytest.mark.parametrize("config_file", CONFIGS_TO_TEST)
def test_compute(config_file):
    """Test that the process can be created with an absolute path config."""
    # Get absolute path to default config
    proc = create_process(configuration_file=config_file)
    proc.compute()

    df_dict = proc.get_dataframes()
    assert df_dict is not None
    assert isinstance(df_dict, dict)
    assert "vector_outputs" in df_dict
    assert df_dict["vector_outputs"] is not None

    json_data = proc.get_json()
    assert json_data is not None
    assert isinstance(json_data, dict)

    plots = proc.list_available_plots()
    assert plots is not None
    assert isinstance(plots, list)
    assert len(plots) > 0

    float_inputs = proc.list_float_inputs()
    assert float_inputs is not None
    assert isinstance(float_inputs, dict)
    assert len(float_inputs.keys()) > 0

    str_inputs = proc.list_str_inputs()
    assert str_inputs is not None
    assert isinstance(str_inputs, dict)
    assert hasattr(proc, "data")

    assert "float_inputs" in proc.data
    assert "vector_outputs" in proc.data
    assert "years" in proc.data

    years = proc.data["years"]
    assert "full_years" in years
    assert "historic_years" in years
    assert "prospective_years" in years
    assert hasattr(proc, "parameters")

    data = proc.data
    assert "vector_outputs" in data

    vector_outputs = data["vector_outputs"]
    assert vector_outputs is not None
    assert len(vector_outputs) > 0


def test_process_models_are_independent():
    """Test that model instances are independent between processes."""
    # Build two processes from a valid config. (The no-argument default path is a
    # separate, known-broken case — its relative resource paths can't resolve, so
    # models.energy/markets are skipped and bottom-up custom models crash in
    # custom_setup; see get_tested_config_files note.)
    config_file = CONFIG_DIR / "config_basic.yaml"
    proc1 = create_process(configuration_file=str(config_file))
    proc2 = create_process(configuration_file=str(config_file))

    proc1.parameters.freight_cagr_reference_periods_values = [0.0]
    assert (
        proc1.parameters.freight_cagr_reference_periods_values
        != proc2.parameters.freight_cagr_reference_periods_values
    ), "Changing parameters in one process should not affect the other process"

    # Models should be different instances
    # Test with a common model that should exist in both
    common_models = set(proc1.models.keys()) & set(proc2.models.keys())
    assert len(common_models) > 0, "AeroMAPSProcessesAssembly should have some common models"

    # Check that at least one model is a different instance
    for model_name in list(common_models)[:3]:  # Test first 3 common models
        assert proc1.models[model_name] is not proc2.models[model_name], (
            f"Model {model_name} should be independent between processes"
        )


def test_process_configuration():
    """Test that the process properly loads the configuration"""

    process = create_process(configuration_file=BASIC_FULL_CONFIG_FILE)
    config = process.config.model_dump()
    assert MERGED_BASIC_FULL_CONFIG | config == config


def test_process_configuration_with_config_model():
    """Test that the process can be configured with an instance of the configuration data model."""
    config = AeroMAPSProcessConfiguration(**read_yaml_file(BASIC_FULL_CONFIG_FILE))
    config.data_directory = Path(BASIC_FULL_CONFIG_FILE).parent
    process = create_process(process_configuration_data_model=config)

    assert isinstance(process.config, AeroMAPSProcessConfiguration)


def test_error_with_config_model_no_directory():
    """Test that an error is raised when a process is instantiated with a configuration model without a data directory."""
    config = AeroMAPSProcessConfiguration()
    with pytest.raises(
        ValueError, match=r"A data directory must be provided when using a .+ model"
    ):
        create_process(process_configuration_data_model=config)


def test_error_with_wrong_configuration_model_object():
    """Test that an error is raise when instantiating a process given an object that's not a configuration model as argument."""
    config = {"foo": "bar"}

    with pytest.raises(TypeError, match=r"Expected a .+, got instead .+"):
        create_process(process_configuration_data_model=config)


def test_configuration_mda_chain_partial_overwrites():
    """Test that a partial overwrite of a mda chain setting field doesn't defaults to GEMSEO's defaults."""
    config = AeroMAPSProcessConfiguration(
        **{"mda_chain_settings": {"max_mda_iter": 5}}
    ).mda_chain_settings

    gemseo_default = MDAChain_Settings()
    aeromaps_default = AeroMAPSProcessConfiguration().mda_chain_settings

    assert (
        config.initialize_defaults
        == aeromaps_default.initialize_defaults
        != gemseo_default.initialize_defaults
    )

    assert config.max_mda_iter == 5 != aeromaps_default.max_mda_iter


# Built with the disciplines, once the parameters are complete, not in common_setup.
MODEL_BLOCKS_BUILT_WITH_DISCIPLINES = {"fleet", "fleet_push"}


def _model_block_names():
    """Names of the models configuration fields that hold a model block."""
    names = set()
    for name, field in ProcessModelsConfiguration.model_fields.items():
        types = typing.get_args(field.annotation) or (field.annotation,)
        if any(isinstance(t, type) and issubclass(t, BaseProcessConfiguration) for t in types):
            names.add(name)
    return names


def test_every_model_block_has_one_builder():
    """Test that each model block is built once, markets first."""
    blocks = [builder.block for builder in AeroMAPSProcess._MODEL_BLOCK_BUILDERS]

    assert len(blocks) == len(set(blocks))
    assert set(blocks) == _model_block_names() - MODEL_BLOCKS_BUILT_WITH_DISCIPLINES
    # The markets push values into the parameters that the other blocks read.
    assert blocks[0] == "markets"


def test_null_model_blocks_are_not_built():
    """Test that a block set to null is skipped while the others keep their order."""
    models = ProcessModelsConfiguration(climate=None, offsets=None)

    active = AeroMAPSProcess._active_model_block_builders(models)

    # life_cycle_assessment is off by default.
    assert [builder.block for builder in active] == ["markets", "energy", "operations"]
