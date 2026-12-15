"""Base configuration for markets."""

from typing import Literal

from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class MarketInputsGrowthConfiguration(BaseProcessConfiguration):
    """Market inputs growth configuration."""

    cagr_reference_periods: list[float]

    cagr_reference_periods_values: list[float]


class BaseMarketInputsInitialConfiguration(BaseProcessConfiguration):
    """Base market inputs initial 2019 share and energy calibration."""

    energy_share_last_historical_year: float


class MarketInputsCovidConfiguration(BaseProcessConfiguration):
    """Market inputs covid configuration."""

    covid_drop_start_year: float
    covid_end_year: float
    covid_end_year_reference_ratio: float


class MarketInputsReferenceConfiguration(BaseProcessConfiguration):
    """MArket inputs reference configuration."""

    reference_cagr_reference_periods: list[float]

    reference_cagr_reference_periods_values: list[float]


class BaseMarketInputsConfiguration(BaseProcessConfiguration):
    """Base market inputs configuration."""

    covid: MarketInputsCovidConfiguration

    reference: MarketInputsReferenceConfiguration

    growth: MarketInputsGrowthConfiguration


class BaseMarketConfiguration(BaseProcessConfiguration):
    """Base configuration for a market."""

    name: str

    traffic_type: Literal["passenger", "freight"]

    traffic_unit: Literal["RPK", "RTK"]
