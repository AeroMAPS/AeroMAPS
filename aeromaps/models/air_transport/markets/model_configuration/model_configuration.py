"""Markets model configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

from pydantic import Field, model_validator
from aeromaps.models.air_transport.markets.model_configuration.freight_market_configuration import (
    FreightMarketConfiguration,
    SharedFreightMarketsConfiguration,
)
from aeromaps.models.air_transport.markets.model_configuration.global_markets_configuration import (
    GlobalMarketsConfiguration,
)
from aeromaps.models.air_transport.markets.model_configuration.passenger_market_configuration import (
    PassengerMarketConfiguration,
    SharedPassengerMarketsConfiguration,
)
from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration
from aeromaps.utils.deep_merge import deep_merge

MarketConfiguration = Annotated[
    PassengerMarketConfiguration | FreightMarketConfiguration,
    Field(discriminator="traffic_type"),
]


class SharedMarketsConfiguration(BaseProcessConfiguration):
    """Shared inputs for the different markets."""

    passenger: SharedPassengerMarketsConfiguration

    freight: SharedFreightMarketsConfiguration


class MarketsModelConfiguration(BaseProcessConfiguration):
    """Markets model configuration."""

    markets_data_file: Path | str | None = "./default_markets/markets.yaml"
    """The the markets model data file path of the process, either relative or absolute."""

    shared_market_inputs: SharedMarketsConfiguration | None = Field(alias="defaults", default=None)

    global_configuration: GlobalMarketsConfiguration | None = Field(alias="global", default=None)

    markets: dict[str, MarketConfiguration] | None = None

    @model_validator(mode="before")
    @classmethod
    def resolve_defaults(cls, data: dict[Any, Any]) -> dict[Any, Any]:
        """Resolve the `defaults` field from the configuration file."""

        if "markets_data_file" in data:
            return data

        data = data.copy()

        defaults = data.get("defaults", {})

        reserved_keys = {"global", "markets", "defaults"}

        markets = {key: value for key, value in data.items() if key not in reserved_keys}

        if "markets" in data:
            markets.update(data.pop("markets"))

        resolved_markets = {}

        for market_id, market_data in markets.items():
            traffic_type = market_data["traffic_type"]

            market_defaults = defaults.get(traffic_type, {})

            resolved_markets[market_id] = deep_merge(
                market_defaults,
                market_data,
            )
            data.pop(market_id)

        data["markets"] = resolved_markets

        return data
