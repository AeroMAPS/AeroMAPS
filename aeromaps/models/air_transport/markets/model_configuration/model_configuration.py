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
from aeromaps.utils.yaml import read_yaml_file

MarketConfiguration = Annotated[
    PassengerMarketConfiguration | FreightMarketConfiguration,
    Field(discriminator="traffic_type"),
]

DEFAULT_CONFIGURATION_PATH = (
    Path(__file__).parents[4] / "resources" / "data" / "default_markets" / "markets.yaml"
)


class MarketsConfiguration(BaseProcessConfiguration):
    """Markets for the markets model."""

    passenger: dict[str, PassengerMarketConfiguration]

    freight: dict[str, FreightMarketConfiguration]


class SharedMarketsConfiguration(BaseProcessConfiguration):
    """Shared inputs for the different markets."""

    passenger: SharedPassengerMarketsConfiguration

    freight: SharedFreightMarketsConfiguration


class MarketsModelConfiguration(BaseProcessConfiguration):
    """Markets model configuration."""

    markets_data_file: Path | str | None = Field(
        default="./default_markets/markets.yaml",
        deprecated="The file field is deprecated and will be removed in the future, use instead model configuration.",
    )
    """The the markets model data file path of the process, either relative or absolute."""

    shared_market_inputs: SharedMarketsConfiguration = Field(alias="defaults")

    global_configuration: GlobalMarketsConfiguration = Field(alias="global")

    markets: MarketsConfiguration

    @model_validator(mode="before")
    @classmethod
    def resolve_defaults(cls, data: dict[Any, Any]) -> dict[Any, Any]:
        """Resolve the `defaults` field from the configuration file."""

        if not isinstance(data, dict):
            return data

        default_file = DEFAULT_CONFIGURATION_PATH

        default_data = read_yaml_file(default_file)

        data = data.copy()

        data = deep_merge(default_data, data)

        defaults = data.get("defaults", {})

        reserved_keys = {"global", "markets", "defaults", "markets_data_file"}

        markets = {key: value for key, value in data.items() if key not in reserved_keys}

        if "markets" in data:
            markets.update(data.pop("markets"))

        resolved_markets = {}

        for market_id, market_data in markets.items():
            traffic_type = market_data["traffic_type"]

            market_defaults = defaults.get(traffic_type, {})

            resolved_markets.setdefault(traffic_type, {})[market_id] = deep_merge(
                market_defaults,
                market_data,
            )
            data.pop(market_id)

        data["markets"] = resolved_markets

        return data
