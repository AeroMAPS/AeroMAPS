"""Markets model configuration."""

from __future__ import annotations

from copy import deepcopy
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

CONFIGURATION_KEYS = {"global", "defaults", "markets_data_file", "markets"}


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

    shared_market_inputs: SharedMarketsConfiguration | None = Field(alias="defaults", default=None)

    global_configuration: GlobalMarketsConfiguration | None = Field(alias="global", default=None)

    markets: MarketsConfiguration | None = None

    @model_validator(mode="before")
    @classmethod
    def distribute_shared_market_inputs(cls, data: dict[Any, Any]) -> dict[Any, Any]:
        """Distribute the `defaults` field from the configuration file into the different markets."""

        if not isinstance(data, dict):
            return data

        data = data.copy()
        data = cls._merge_default_configuration(data)

        defaults = data.get("defaults", {})

        markets = cls._extract_markets(data)

        data["markets"] = cls._resolve_market_defaults(markets, defaults)

        return data

    @classmethod
    def _get_default_config_data(cls, file_path: str | Path) -> dict[Any, Any]:
        """Get the default configuration from the data."""
        return read_yaml_file(file_path)

    @classmethod
    def _extract_markets(cls, data: dict[Any, Any]) -> dict[Any, Any]:
        """Extract the markets data."""

        markets = {key: data.pop(key) for key in set(data) if key not in CONFIGURATION_KEYS}

        markets.update(data.get("markets", {}))

        return markets

    @classmethod
    def _merge_default_configuration(cls, data: dict[Any, Any]) -> dict[Any, Any]:
        """Merge the model configuration onto the default model configuration."""
        default_data = deepcopy(cls._get_default_config_data(DEFAULT_CONFIGURATION_PATH))
        has_markets = bool(set(data) - CONFIGURATION_KEYS)
        if has_markets:
            default_data = {
                key: value for key, value in default_data.items() if key in CONFIGURATION_KEYS
            }

        return deep_merge(default_data, data)

    @classmethod
    def _resolve_market_defaults(
        cls, markets: dict[Any, Any], defaults: dict[Any, Any]
    ) -> dict[Any, Any]:
        """Distribute the shared data unto the different markets."""

        resolved_markets = {}

        for market_id, market_data in markets.items():
            traffic_type = market_data["traffic_type"]

            market_defaults = defaults.get(traffic_type, {})

            resolved_markets.setdefault(traffic_type, {})[market_id] = deep_merge(
                market_defaults,
                market_data,
            )

        return resolved_markets
