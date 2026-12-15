"""Base climate model settings."""

from __future__ import annotations
from pathlib import Path
from typing import Any, ClassVar, Literal

from pydantic import field_validator, model_validator

from aeromaps.models.impacts.climate.model_configuration.species_settings import (
    SPECIES_SETTINGS_MODELS,
    BaseSpeciesSettings,
)
from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration
from aeromaps.utils.deep_merge import deep_merge
from aeromaps.utils.yaml import read_yaml_file


MODELS_DATA_DIR = Path(__file__).parents[4] / "resources" / "data" / "default_climate_models"


class ClimateModelConfiguration(BaseProcessConfiguration):
    """Base class for climate models settings."""

    climate_model_data_file: Path | str | None = "./default_climate_models/climate_model_fair.yaml"
    """The the climate model data file path of the process, either relative or absolute.
    FaIR (default), available models: GWP*, IPCC or LWE — see default_climate_models/.

    .. DEPRECATING WARNING ::
    using a climate model  data file will be deprecated in the future, please use
    instead the configuration field of the model.
    """

    climate_model: Literal["FaIR", "GWP*", "IPCC", "LWE"] | None = "FaIR"
    """The name of the climate model to be used by the process.
    
    FaIR (default), available models: FaIR, GWP*, IPCC, LWE.
    """

    species_settings: dict[str, BaseSpeciesSettings] | None = None
    """The settings for the different atmospheric species."""

    model_settings: dict[str, Any] | None = None
    """Optional extra settings for the model."""

    _DEFAULT_CLIMATE_MODELS: ClassVar[dict[str, Path]] = {
        "FaIR": MODELS_DATA_DIR / "climate_model_fair.yaml",
        "GWP*": MODELS_DATA_DIR / "climate_model_gwpstar.yaml",
        "IPCC": MODELS_DATA_DIR / "climate_model_ipcc.yaml",
        "LWE": MODELS_DATA_DIR / "climate_model_lwe.yaml",
    }

    @model_validator(mode="before")
    @classmethod
    def load_default_configuration(cls, data: Any):

        if not isinstance(data, dict):
            return data

        data = data.copy()
        climate_model = data.get("climate_model", None)
        file_path = data.get("climate_model_data_file")

        if file_path is None:
            model = climate_model or "FaIR"
            default_file = cls._DEFAULT_CLIMATE_MODELS[model]
            default_data = read_yaml_file(str(default_file))
            data = deep_merge(default_data, data)
        else:
            data["climate_model"] = climate_model
        return data

    @field_validator("species_settings", mode="before")
    @classmethod
    def validate_species_settings(
        cls, value: dict[str, BaseSpeciesSettings]
    ) -> dict[str, BaseSpeciesSettings]:
        validated = {}

        for species_name, settings in value.items():
            settings_model = SPECIES_SETTINGS_MODELS.get(
                species_name,
                BaseSpeciesSettings,
            )

            validated[species_name] = settings_model.model_validate(settings)

        return validated

    def rebuild_from_file(self, data_file_path: Path) -> ClimateModelConfiguration:
        """Rebuild the data model using the model data file.

        Args:
            data_file_path: The resolved data file path.

        Returns:
            The validated model from the data file.
        """
        data = read_yaml_file(data_file_path) | {"climate_model_data_file": data_file_path}
        return ClimateModelConfiguration.model_validate(data)
