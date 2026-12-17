"""Test markets model configuration."""

from pathlib import Path

import pytest

from aeromaps.models.air_transport.markets.model_configuration.model_configuration import (
    MarketsModelConfiguration,
)
from aeromaps.utils.yaml import read_yaml_file

CUSTOM_MARKETS_DATA = Path(__file__).parent / "dummy_markets.yaml"


def test_load_default_configuration():
    """Test that the configuration properly load the default yaml file and distribute the shared inputs to the corresponding markets."""

    config = MarketsModelConfiguration()

    assert config.global_configuration.demand.model == "cagr"

    assert config.markets.passenger["short_range"].inputs.covid.covid_drop_start_year == 66.0
    assert (
        config.markets.passenger["short_range"].inputs.initial.rpk_share_last_historical_year
        == 27.2
    )

    assert config.markets.freight["freight"].inputs.initial.rtk_share_last_historical_year == 100.0
    assert config.markets.freight["freight"].inputs.growth.cagr_reference_periods_values[0] == 3.0

    assert (
        config.shared_market_inputs.passenger.inputs.load_factor.covid_load_factor_2020
        == config.markets.passenger["short_range"].inputs.load_factor.covid_load_factor_2020
    )


@pytest.mark.parametrize("elasticity", [True, False])
def test_elasticity_demand_model_overwrite(elasticity: bool):
    """Test that the demand model is `cagr_elasticity` if not is given and `use_elasticity`is True."""

    config = MarketsModelConfiguration(**{"global": {"elasticity": {"use_elasticity": elasticity}}})

    assert config.global_configuration.demand.model == "cagr_elasticity" if elasticity else "cagr"


def test_custom_markets_configuration():
    """Test that the configuration properly loads custom data."""

    custom_markets = read_yaml_file(CUSTOM_MARKETS_DATA)

    config = MarketsModelConfiguration(**custom_markets)

    assert {"regional", "intercontinental"}.issubset(config.markets.passenger)

    dummy_freight_covid_end = custom_markets["defaults"]["freight"]["inputs"]["covid"][
        "covid_end_year"
    ]

    assert (
        dummy_freight_covid_end
        == config.markets.freight["air_cargo"].inputs.covid.covid_end_year
        == 3000
    )
