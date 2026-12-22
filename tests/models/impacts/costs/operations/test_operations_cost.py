"""Test the operations cost models."""

import pandas as pd
import pytest

from aeromaps.models.impacts.costs.operations.operations_cost import LoadFactorEfficiencyCost
from aeromaps.models.parameters import Parameters

COST_FINAL_VALUE = 0.001  # €/ASK
YEARS = range(2000, 2051)


@pytest.fixture
def model():
    parameters = Parameters()
    parameters.climate_historic_start_year = 1940
    parameters.historic_start_year = 2000
    parameters.prospection_start_year = 2020
    parameters.end_year = 2050
    return LoadFactorEfficiencyCost(parameters=parameters)


@pytest.mark.parametrize("change", [0.0, 1.4e-14], ids=["flat", "float_noise"])
def test_load_factor_cost_is_zero_without_a_load_factor_change(model, change):
    """No measure is applied, so the cost is zero rather than 0/0 (#191)."""
    load_factor = pd.Series(82.4, index=YEARS)
    load_factor.loc[2020:] += change

    cost = model.compute(COST_FINAL_VALUE, load_factor)

    assert (cost == 0.0).all()


def test_load_factor_cost_follows_the_load_factor_change(model):
    load_factor = pd.Series([80.0] * 20 + [80.0 + 5.0 * i / 30 for i in range(31)], index=YEARS)

    cost = model.compute(COST_FINAL_VALUE, load_factor)

    assert cost[2019] == 0.0
    assert cost[2035] == pytest.approx(COST_FINAL_VALUE / 2)
    assert cost[2050] == pytest.approx(COST_FINAL_VALUE)
