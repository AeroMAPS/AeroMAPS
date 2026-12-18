"""The load factor cost must stay defined when the load factor does not change (#191).

``LoadFactorEfficiencyCost`` spreads the final cost along the load factor trajectory,
``cost_final_value * (load_factor - init) / (end - init)``. A scenario that keeps the
load factor at its last historical value gives ``0/0``; with price-elastic demand the
NaN reaches the airfare, a coupling variable, and the run fails.

No load factor measure is applied, so nothing is paid for: the cost is zero. The
comparison tolerates float noise, since the load factor reaching the model is computed
and a change of a few ulps would otherwise bill an arbitrary share of the final cost.
"""

import importlib.resources

import numpy as np
import pandas as pd
import pytest
import yaml

from aeromaps import create_process
from aeromaps.models.impacts.costs.operations.operations_cost import (
    LoadFactorEfficiencyCost,
)

HISTORIC_START, PROSPECTION_START, END = 2000, 2020, 2050
COST_FINAL_VALUE = 0.001  # €/ASK
YEARS = range(HISTORIC_START, END + 1)


class _Parameters:
    """Minimal stand-in for the process parameters object a model needs to build ``df``."""

    climate_historic_start_year = 1940
    historic_start_year = HISTORIC_START
    prospection_start_year = PROSPECTION_START
    end_year = END


def _cost(load_factor):
    model = LoadFactorEfficiencyCost("load_factor_efficiency_cost", parameters=_Parameters())
    return model.compute(
        load_factor_cost_non_energy_per_ask_final_value=COST_FINAL_VALUE,
        load_factor=load_factor,
    )


def _flat(value=82.4):
    return pd.Series(value, index=YEARS, dtype=float)


def _rising():
    return pd.Series(
        [80.0] * 20 + [80.0 + 5.0 * i / 30 for i in range(31)], index=YEARS, dtype=float
    )


# --------------------------------------------------------------------------------
# The defect itself, reproduced
# --------------------------------------------------------------------------------


def test_the_old_ratio_returned_nan_with_a_flat_load_factor():
    """The pre-fix formula, verbatim, on a flat load factor."""
    load_factor = _flat()
    init, end = load_factor[PROSPECTION_START - 1], load_factor[END]

    with np.errstate(invalid="ignore"):
        old = COST_FINAL_VALUE * (load_factor - init) / (end - init)

    assert old.isna().all(), "expected 0/0; this test no longer reproduces anything"


# --------------------------------------------------------------------------------
# The fix
# --------------------------------------------------------------------------------


def test_a_flat_load_factor_costs_nothing():
    cost = _cost(_flat())

    assert np.isfinite(cost.to_numpy()).all()
    assert (cost == 0.0).all()


def test_float_noise_on_a_flat_load_factor_costs_nothing():
    """A change of a few ulps is no measure; the old ratio billed the whole final cost."""
    load_factor = _flat()
    load_factor.loc[PROSPECTION_START:] = 82.4 + 1.4e-14

    cost = _cost(load_factor)

    assert (cost == 0.0).all()


def test_a_flat_load_factor_does_not_mutate_its_input():
    load_factor = _flat()
    before = load_factor.copy()

    _cost(load_factor)

    pd.testing.assert_series_equal(load_factor, before)


def test_a_flat_load_factor_keeps_the_nan_pattern_of_the_load_factor():
    """An undefined year stays undefined; only the 0/0 is resolved."""
    load_factor = _flat()
    load_factor.iloc[0] = np.nan

    cost = _cost(load_factor)

    assert np.isnan(cost.iloc[0])
    assert (cost.iloc[1:] == 0.0).all()


def test_a_changing_load_factor_is_unchanged():
    load_factor = _rising()
    init = load_factor[PROSPECTION_START - 1]

    cost = _cost(load_factor)

    expected = COST_FINAL_VALUE * (load_factor - init) / (load_factor[END] - init)
    pd.testing.assert_series_equal(cost, expected, check_names=False, rtol=0, atol=0)
    assert cost[END] == pytest.approx(COST_FINAL_VALUE)


# --------------------------------------------------------------------------------
# The case that exposed it: price-elastic demand with a flat load factor
# --------------------------------------------------------------------------------

STANDARDS = [
    "models_traffic",
    "models_efficiency_top_down",
    "models_energy_with_fuel_effect",
    "models_offset",
    "models_emissions",
    "models_sustainability",
    "models_energy_cost",
    "models_operation_cost_top_down",
]


def _one_passenger_market_config(directory, elastic):
    """One passenger market, so the region's load factor reaches the cost unaggregated."""
    source = importlib.resources.files("aeromaps").joinpath(
        "resources/data/default_markets/markets.yaml"
    )
    markets = yaml.safe_load(source.read_text())
    for market in ("short_range", "medium_range", "long_range"):
        del markets[market]
    markets["passenger"] = {
        "name": "Passenger",
        "traffic_type": "passenger",
        "traffic_unit": "RPK",
        "inputs": {
            "initial": {
                "rpk_share_last_historical_year": 100.0,
                "energy_share_last_historical_year": 85.0,
            },
            "costs": {"doc_non_energy_per_ask_dropin_fuel_init": 0.0335},
        },
    }
    if elastic:
        markets["global"]["demand"] = {"model": "cagr_elasticity"}
        markets["global"]["elasticity"]["use_elasticity"] = True
    (directory / "markets.yaml").write_text(yaml.safe_dump(markets, sort_keys=False))

    configuration = {
        "models": {
            "markets": {"markets_data_file": str(directory / "markets.yaml")},
            "climate": {"climate_model_data_file": "default"},
            "energy": {
                "energy_carriers_model_data_file": "default",
                "resources_model_data_file": "default",
                "processes_model_data_file": "default",
            },
            # The packaged fleet names the legacy markets, which this file replaces.
            "fleet": None,
            "standards": STANDARDS,
        }
    }
    (directory / "config.yaml").write_text(yaml.safe_dump(configuration))
    return str(directory / "config.yaml")


def test_elastic_demand_computes_with_a_flat_load_factor(tmp_path):
    """Raised ``CO2 contains NaN values`` before the fix (#191)."""
    fixed = create_process(configuration_file=_one_passenger_market_config(tmp_path, False))
    fixed.compute()
    last_historical_year = fixed.parameters.prospection_start_year - 1
    flat = float(fixed.data["vector_outputs"]["load_factor_passenger"].loc[last_historical_year])

    process = create_process(configuration_file=_one_passenger_market_config(tmp_path, True))
    process.parameters.passenger_load_factor_end_year = flat
    process.compute()

    df = process.data["vector_outputs"]
    prospective = df.loc[process.parameters.prospection_start_year : process.parameters.end_year]
    assert np.isfinite(prospective["airfare_per_rpk"].to_numpy()).all()
    assert np.isfinite(prospective["rpk"].to_numpy()).all()
    assert (prospective["load_factor_cost_non_energy_per_ask"] == 0.0).all()
