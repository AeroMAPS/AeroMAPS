"""Test markets model configuration."""

from pathlib import Path

from aeromaps.models.air_transport.markets.model_configuration.model_configuration import (
    MarketsModelConfiguration,
)
from aeromaps.utils.yaml import read_yaml_file


REF_CONFIG = Path(__file__).parent / "markets.yaml"


def test_load_configuration():
    """Test that the configuration properly load the yaml file."""
    data = read_yaml_file(REF_CONFIG)

    config = MarketsModelConfiguration(**data)

    assert config.global_configuration.demand.model == "cagr"

    assert config.markets["short_range"].inputs.covid.covid_drop_start_year == 66.0
    assert config.markets["short_range"].inputs.initial.rpk_share_last_historical_year == 27.2

    assert config.markets["freight"].inputs.initial.rtk_share_last_historical_year == 100.0
    assert config.markets["freight"].inputs.growth.cagr_reference_periods_values[0] == 3.0
