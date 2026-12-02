"""Test for the climate model configuration."""

import pytest

from aeromaps.models.impacts.climate.model_configuration.model_configuration import (
    ClimateModelConfiguration,
)


@pytest.mark.parametrize("model_name", ["FaIR", "GWP*", "IPCC", "LWE"])
def test_climate_model_configuration_default_models(model_name):
    """Test the settings loader function."""

    config = ClimateModelConfiguration(**{"climate_model": model_name})

    assert isinstance(config, ClimateModelConfiguration)
    assert config.climate_model == model_name


def test_model_is_loaded_from_default_file():
    """Test that when passing a default file the model loads the corresponding data."""
    config = ClimateModelConfiguration(climate_model_data_file="climate_model_ipcc.yaml")

    assert config.climate_model == "IPCC"


def test_settings_overwrite():
    """Test that when overwriting a field in the setting, deeply merges with the rest of the settings."""

    config = ClimateModelConfiguration(
        climate_model="IPCC", **{"species_settings": {"Contrails": {"sensitivity_rf": 1000.0}}}
    )

    assert config.climate_model == "IPCC"
    assert config.species_settings["Contrails"].sensitivity_rf == 1000.0
    assert config.species_settings["Contrails"].ratio_erf_rf == 0.42
