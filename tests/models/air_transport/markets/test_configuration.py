"""Test markets model configuration."""

import pytest

from aeromaps.models.air_transport.markets.model_configuration.model_configuration import (
    MarketsModelConfiguration,
)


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
