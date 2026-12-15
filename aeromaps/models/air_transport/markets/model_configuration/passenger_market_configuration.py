"""Passenger market configuration."""

from typing import Literal

from aeromaps.models.air_transport.markets.model_configuration.base_market_configuration import (
    BaseMarketConfiguration,
    BaseMarketInputsConfiguration,
    BaseMarketInputsInitialConfiguration,
)
from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class PassengerMarketInputsInitialCalibration(BaseMarketInputsInitialConfiguration):
    """Passenger market inputs initial 2019 share and energy calibration."""

    rpk_share_last_historical_year: float


class PassengerMarketLoadFactorInputsConfiguration(BaseProcessConfiguration):
    """Passenger market load factor inputs configuration."""

    model: Literal["quadratic", "simple_interpolation"] = "quadratic"
    load_factor_end_year: float
    covid_load_factor_2020: float


class PassengerMarketCostsInputsConfiguration(BaseProcessConfiguration):
    """Passenger market costs inputs."""

    doc_non_energy_per_ask_dropin_fuel_gain: float

    relative_doc_non_energy_per_ask_hydrogen_wrt_dropin: float

    relative_doc_non_energy_per_ask_electric_wrt_dropin: float


class PassengerMarketMeasuresInputsConfiguration(BaseProcessConfiguration):
    """Passenger market measures inputs configuration."""

    measures_final_impact: float
    measures_start_year: float
    measures_duration: float


class PassengerMarketEfficiencySimpleInputsConfiguration(BaseProcessConfiguration):
    """Passenger market efficiency simple inputs configuration."""

    energy_per_ask_dropin_fuel_gain_reference_years: list[float]
    energy_per_ask_dropin_fuel_gain_reference_years_values: list[float]
    hydrogen_final_market_share: float
    hydrogen_introduction_year: float
    electric_final_market_share: float
    electric_introduction_year: float
    relative_energy_per_ask_hydrogen_wrt_dropin_reference_years: list[float]
    relative_energy_per_ask_hydrogen_wrt_dropin_reference_years_values: list[float]
    relative_energy_per_ask_electric_wrt_dropin_reference_years: list[float]
    relative_energy_per_ask_electric_wrt_dropin_reference_years_values: list[float]


class SharedPassengerMarketsInputsConfiguration(BaseMarketInputsConfiguration):
    """Shared inputs for the different passenger markets."""

    costs: PassengerMarketCostsInputsConfiguration

    load_factor: PassengerMarketLoadFactorInputsConfiguration

    efficiency_simple: PassengerMarketEfficiencySimpleInputsConfiguration

    measures: PassengerMarketMeasuresInputsConfiguration


class PassengerMarketCostsInitInputsInitConfiguration(PassengerMarketCostsInputsConfiguration):
    """Passenger market cost with init field."""

    doc_non_energy_per_ask_dropin_fuel_init: float


class SharedPassengerMarketsConfiguration(BaseProcessConfiguration):
    """Shared passenger markets configuration."""

    inputs: SharedPassengerMarketsInputsConfiguration


class PassengerMarketInputsConfiguration(SharedPassengerMarketsInputsConfiguration):
    """Passenger market inputs configuration."""

    initial: PassengerMarketInputsInitialCalibration

    costs: PassengerMarketCostsInitInputsInitConfiguration


class PassengerMarketConfiguration(BaseMarketConfiguration):
    """Passenger market configuration."""

    traffic_type: Literal["passenger"] = "passenger"
    traffic_unit: Literal["RPK"] = "RPK"
    inputs: PassengerMarketInputsConfiguration
