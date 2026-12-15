"""Freight market configuration."""

from typing import Literal

from aeromaps.models.air_transport.markets.model_configuration.base_market_configuration import (
    BaseMarketConfiguration,
    BaseMarketInputsConfiguration,
    BaseMarketInputsInitialConfiguration,
)
from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class FreightMarketInputsInitialConfiguration(BaseMarketInputsInitialConfiguration):
    """Freight market inputs initial 2019 share and energy calibration."""

    rtk_share_last_historical_year: float


class FreightMarketEfficiencySimpleInputsConfiguration(BaseProcessConfiguration):
    """Freight market efficiency simple inputs configuration."""

    energy_per_rtk_dropin_fuel_gain_reference_years: list[float] | None
    energy_per_rtk_dropin_fuel_gain_reference_years_values: list[float] | None


class SharedFreightMarketsInputsConfiguration(BaseMarketInputsConfiguration):
    """The shared inputs for the different freight markets."""

    efficiency_simple: FreightMarketEfficiencySimpleInputsConfiguration | None = None


class SharedFreightMarketsConfiguration(BaseProcessConfiguration):
    """The shared freight markets configuration."""

    inputs: SharedFreightMarketsInputsConfiguration


class FreightMarketInputsConfiguration(SharedFreightMarketsInputsConfiguration):
    """Freight market inputs configuration."""

    initial: FreightMarketInputsInitialConfiguration


class FreightMarketConfiguration(BaseMarketConfiguration):
    """Freight market configuration."""

    traffic_type: Literal["freight"] = "freight"
    traffic_unit: Literal["RTK"] = "RTK"
    inputs: FreightMarketInputsConfiguration
