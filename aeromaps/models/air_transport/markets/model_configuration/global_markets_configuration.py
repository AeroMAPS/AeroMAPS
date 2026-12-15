"""Global markets configuration."""

from typing import Literal

from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class MarketsGlobalDemandConfiguration(BaseProcessConfiguration):
    """Markets global demand configuration."""

    model: Literal["cagr", "cagr_elasticity", "constant_elasticity", "logistic_income"] = "cagr"


class MarketsGlobalElasticityConfiguration(BaseProcessConfiguration):
    """Markets global elasticity configuration."""

    use_elasticity: bool

    price_elasticity: float

    initial_airfare_per_rpk: float


class GlobalMarketsConfiguration(BaseProcessConfiguration):
    """Global markets configuration."""

    demand: MarketsGlobalDemandConfiguration = MarketsGlobalDemandConfiguration()

    elasticity: MarketsGlobalElasticityConfiguration
