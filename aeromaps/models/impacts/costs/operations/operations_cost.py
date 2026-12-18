# @Time : 06/02/2024 15:07
# @Author : a.salgas
# @File : operations_cost.py
# @Software: PyCharm
"""
operations_costs
===============================
Module to compute aircraft operations costs.
"""

import math

import pandas as pd
from aeromaps.models.base import AeroMAPSModel


class OperationalEfficiencyCost(AeroMAPSModel):
    """
    Class to compute operational efficiency costs.

    Parameters
    --------------
    name : str
        Name of the model instance ('operational_efficiency_cost' by default).
    """

    def __init__(self, name="operational_efficiency_cost", *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    def compute(
        self,
        operational_efficiency_cost_non_energy_per_ask_final_value: float,
        operations_final_gain: float,
        operations_gain: pd.Series,
    ) -> pd.Series:
        """
        Execute the computation of operational efficiency costs.

        A zero final gain means no measure is targeted, hence no cost, rather than 0/0.

        Parameters
        ----------
        operational_efficiency_cost_non_energy_per_ask_final_value
            Extra cost related to implementation of operational efficiency measures [€/ASK].
        operations_final_gain
            Final impact of operational improvements in terms of percentage reduction in fuel consumption per ASK [%].
        operations_gain
            Impact of operational improvements in terms of percentage reduction in fuel consumption per ASK [%].

        Returns
        -------
        operational_efficiency_cost_non_energy_per_ask
            Operational efficiency cost non-energy per ASK [€/ASK].
        """
        if operations_final_gain == 0:
            operational_efficiency_cost_non_energy_per_ask = operations_gain * 0.0
        else:
            operational_efficiency_cost_non_energy_per_ask = (
                operational_efficiency_cost_non_energy_per_ask_final_value
                * operations_gain
                / operations_final_gain
            )
        self.df.loc[:, "operational_efficiency_cost_non_energy_per_ask"] = (
            operational_efficiency_cost_non_energy_per_ask
        )

        return operational_efficiency_cost_non_energy_per_ask


class LoadFactorEfficiencyCost(AeroMAPSModel):
    """
    Class to compute load factor efficiency costs.

    Parameters
    --------------
    name : str
        Name of the model instance ('load_factor_efficiency_cost' by default).
    """

    def __init__(self, name="load_factor_efficiency_cost", *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    def compute(
        self,
        load_factor_cost_non_energy_per_ask_final_value: float,
        load_factor: pd.Series,
    ) -> pd.Series:
        """
        Execute the computation of load factor efficiency costs.

        A load factor that does not change means no measure is applied, hence no cost,
        rather than 0/0. The comparison tolerates float noise, since the load factor is
        computed and a change of a few ulps would otherwise bill an arbitrary share of the
        final cost.

        Parameters
        ----------
        load_factor_cost_non_energy_per_ask_final_value
            Extra cost related to implementation of load factor efficiency measures [€/ASK].
        load_factor
            Mean aircraft load factor [%].

        Returns
        -------
        load_factor_cost_non_energy_per_ask
            Load factor efficiency cost non-energy per ASK [€/ASK].
        """
        load_factor_init = load_factor[self.prospection_start_year - 1]
        load_factor_end_year_value = load_factor[self.end_year]
        if math.isclose(load_factor_end_year_value, load_factor_init, rel_tol=1e-9):
            load_factor_cost_non_energy_per_ask = load_factor * 0.0
        else:
            load_factor_cost_non_energy_per_ask = (
                load_factor_cost_non_energy_per_ask_final_value
                * (load_factor - load_factor_init)
                / (load_factor_end_year_value - load_factor_init)
            )
        self.df.loc[:, "load_factor_cost_non_energy_per_ask"] = load_factor_cost_non_energy_per_ask

        return load_factor_cost_non_energy_per_ask
