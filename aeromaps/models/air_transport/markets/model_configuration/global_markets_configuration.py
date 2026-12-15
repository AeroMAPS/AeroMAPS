"""Global markets configuration."""

from typing import Literal

from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class MarketsGlobalDemandConfiguration(BaseProcessConfiguration):
    """Markets global demand configuration."""

    model: Literal["cagr", "cagr_elasticity", "constant_elasticity", "logistic_income"] = "cagr"


class MarketsGlobalElasticityConfiguration(BaseProcessConfiguration):
    """Markets global elasticity configuration."""

    use_elasticity: bool = False

    price_elasticity: float = -0.9

    initial_airfare_per_rpk: float = 0.09236379319842411


class GlobalMarketsConfiguration(BaseProcessConfiguration):
    """Global markets configuration."""

    demand: MarketsGlobalDemandConfiguration = MarketsGlobalDemandConfiguration()

    elasticity: MarketsGlobalElasticityConfiguration = MarketsGlobalElasticityConfiguration()
