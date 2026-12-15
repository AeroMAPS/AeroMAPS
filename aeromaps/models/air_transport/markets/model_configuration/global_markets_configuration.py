"""Global markets configuration."""

from typing import Any, Literal

from pydantic import model_validator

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

    @model_validator(mode="before")
    @classmethod
    def demand_model_check_wrt_elasticity(cls, data: dict[Any, Any]) -> dict[Any, Any]:
        """Validate the default demand model wrt the elasticity."""

        data = data.copy()

        use_elasticity = data.get("elasticity", {}).get("use_elasticity")

        demand_model = data.get("demand", {}).get("model")

        if (not demand_model or demand_model == "cagr") and use_elasticity:
            data.setdefault("demand", {})["model"] = "cagr_elasticity"

        return data
