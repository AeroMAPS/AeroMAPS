"""Global markets configuration."""

from typing import Any, Literal

from pydantic import model_validator

from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class MarketsGlobalDemandConfiguration(BaseProcessConfiguration):
    """Markets global demand configuration."""

    model: Literal["cagr", "cagr_elasticity", "constant_elasticity", "logistic_income"] = "cagr"
    """
    `cagr`               — CAGR RPKMarket chain (no price feedback);
    `cagr_elasticity`    — CAGR chain + RPKElasticity (airfare feedback);
    `constant_elasticity`— RPKPriceIncomeElasticity (income/price model);
    `logistic_income`    — RPKLogisticIncomePriceElasticity.
    `constant_elasticity` and ``logistic_income`` are independent demand models
    that carry their own cost feedback (reading ``doc_net_energy_per_rpk_mean``);
    when selected the CAGR chain / RPKElasticity are not instantiated and the
    `elasticity` block is ignored.
    """


class MarketGlobalLoadFactorConfiguration(BaseProcessConfiguration):
    """Market global load factor configuration."""

    model: Literal["quadratic", "simple_interpolation"] | None = "quadratic"
    """Selects the per-market load factor model:

    `quadratic`            — LoadFactorMarket (quadratic curve, default);
    `simple_interpolation` — LoadFactorMarketSimpleInterpolation
        (piece-wise linear via aeromaps_interpolation_function).
    """


class MarketsGlobalElasticityConfiguration(BaseProcessConfiguration):
    """Markets global elasticity configuration."""

    use_elasticity: bool
    """Whether the cost-feedback elasticity layer is wired into the discipline graph."""

    price_elasticity: float

    initial_airfare_per_rpk: float


class GlobalMarketsConfiguration(BaseProcessConfiguration):
    """Global markets configuration."""

    demand: MarketsGlobalDemandConfiguration = MarketsGlobalDemandConfiguration()

    elasticity: MarketsGlobalElasticityConfiguration
    """
    Price elasticity of demand — global calibration (not per-market for now).
    Used only by `demand.model: cagr_elasticity`. `use_elasticity: true` is a
    legacy alias for that mode (kept for configs predating `demand.model`).
    """

    load_factor: MarketGlobalLoadFactorConfiguration = MarketGlobalLoadFactorConfiguration()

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
