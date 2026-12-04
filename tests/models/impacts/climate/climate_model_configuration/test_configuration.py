"""Test for the climate model configuration."""

from pathlib import Path

import pytest

from aeromaps.models.impacts.climate.model_configuration.model_configuration import (
    ClimateModelConfiguration,
)

DAT_DIR = Path(__file__).parent.parent / "data"
CUSTOM_MODEL_FILE = DAT_DIR / "climate_model_lwe_low_contrails.yaml"


@pytest.mark.parametrize("model_name", ["FaIR", "GWP*", "IPCC", "LWE"])
def test_climate_model_configuration_default_models(model_name):
    """Test the settings loader function."""

    config = ClimateModelConfiguration(**{"climate_model": model_name})

    assert isinstance(config, ClimateModelConfiguration)
    assert config.climate_model == model_name


def test_model_is_loaded_from_default_file():
    """Test that the model is can be built from a representative configuration file."""
    default = ClimateModelConfiguration(climate_model_data_file=CUSTOM_MODEL_FILE)
    assert default.climate_model is None
    assert default.species_settings is None
    assert default.model_settings is None
    config = default.rebuild_from_file(CUSTOM_MODEL_FILE)
    assert config.climate_model_data_file == CUSTOM_MODEL_FILE
    assert config.climate_model == "LWE"
    assert config.species_settings["Contrails"].sensitivity_rf == 1.1e-12
    assert "tcre" in config.model_settings
    assert "rcp" not in config.model_settings


def test_settings_overwrite():
    """Test that when overwriting a field in the setting, deeply merges with the rest of the settings."""

    config = ClimateModelConfiguration(
        climate_model="IPCC", **{"species_settings": {"Contrails": {"sensitivity_rf": 1000.0}}}
    )

    assert config.climate_model == "IPCC"
    assert config.species_settings["Contrails"].sensitivity_rf == 1000.0
    assert config.species_settings["Contrails"].ratio_erf_rf == 0.42
