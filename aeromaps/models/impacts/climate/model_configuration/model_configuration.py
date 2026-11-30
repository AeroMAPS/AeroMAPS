"""Base climate model settings."""

from __future__ import annotations
from pathlib import Path
from typing import Any, ClassVar

from aeromaps.models.impacts.climate.model_configuration.species_settings import SpeciesSettings
from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class ClimateModelConfiguration(BaseProcessConfiguration):
    """Base class for climate models settings."""

    climate_model_data_file: Path | str | None = "./default_climate_models/climate_model_fair.yaml"
    """The the climate model data file path of the process, either relative or absolute.
    FaIR (default), available models: GWP*, IPCC or LWE — see default_climate_models/.

    .. DEPRECATING WARNING ::
    using a climate model  data file will be deprecated in the future, please use
    instead the configuration field of the model.
    """

    climate_model: str | None = "FaIR"
    """The name of the climate model to be used by the process.
    
    FaIR (default), available models: FaIR, GWP*, IPCC, LWE.
    """

    species_settings: SpeciesSettings = None
    """The settings for the different atmospheric species."""

    model_settings: dict[str, Any] | None = None
    """Optional extra settings for the model."""

    _default_settings: ClassVar[dict | None] = None

    _instances: ClassVar[dict[str, ClimateModelConfiguration]] = {}

    def __init__(self, /, **data: Any):
        default_settings = self._default_settings
        user_data = data
        if default_settings:
            data = default_settings
        if user_data:
            data.update(user_data)
        super().__init__(**data)

    def register_instance(self):
        """Register a model settings instance."""
        if self.climate_model in ClimateModelConfiguration._instances:
            raise ValueError(
                f"Climate Model settings {self.climate_model} exists already in the registry."
            )
        ClimateModelConfiguration._instances.update({self.climate_model: self})
