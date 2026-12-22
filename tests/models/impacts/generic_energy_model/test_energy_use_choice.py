"""Volumes left to the default pathway by :class:`EnergyUseChoice`."""

import numpy as np
import pandas as pd
import pytest

from aeromaps.models.impacts.generic_energy_model.common.energy_carriers_manager import (
    EnergyCarrierManager,
    EnergyCarrierMetadata,
)
from aeromaps.models.impacts.generic_energy_model.common.energy_use_choice import EnergyUseChoice

YEARS = pd.RangeIndex(2020, 2051)


class _Parameters:
    climate_historic_start_year = 1940
    historic_start_year = 2020
    prospection_start_year = 2025
    end_year = 2050


def _volumes_and_shares(energy_consumption, biofuel_share, electrofuel_share):
    def carrier(name, origin, **kwargs):
        return EnergyCarrierMetadata(
            name=name, aircraft_type="dropin_fuel", energy_origin=origin, **kwargs
        )

    model = EnergyUseChoice(
        "energy_use_choice",
        {},
        EnergyCarrierManager(
            [
                carrier("fossil_kerosene", "fossil", default=True),
                carrier("biofuel", "biomass", mandate_type="share"),
                carrier("electrofuel", "electricity", mandate_type="share"),
            ]
        ),
        parameters=_Parameters(),
    )
    energy = pd.Series(energy_consumption, index=YEARS)
    return model.compute(
        {
            "energy_consumption": energy,
            "energy_consumption_dropin_fuel": energy,
            "biofuel_mandate_share": pd.Series(biofuel_share, index=YEARS),
            "electrofuel_mandate_share": pd.Series(electrofuel_share, index=YEARS),
        }
    )


# 63.3 + 36.7 leaves round-off on some volumes only; 100 + 0 never does.
@pytest.mark.parametrize("shares", [(63.3, 36.7), (100.0, 0.0)])
def test_a_full_mandate_leaves_no_fossil_round_off(shares):
    """Otherwise the fossil share is NaN or a value depending on the MDA iteration (#198)."""
    energy = np.linspace(1.0e13, 1.7e13, len(YEARS))

    output = _volumes_and_shares(energy, *shares)

    assert (output["fossil_kerosene_energy_consumption"] == 0.0).all()
    assert output["fossil_kerosene_share_fossil"].isna().all()


def test_a_small_fossil_remainder_is_kept():
    output = _volumes_and_shares(1.0e13, 63.3, 36.6999)

    np.testing.assert_allclose(output["fossil_kerosene_energy_consumption"], 1.0e7, rtol=1e-6)
    np.testing.assert_allclose(output["fossil_kerosene_share_fossil"], 100.0)
