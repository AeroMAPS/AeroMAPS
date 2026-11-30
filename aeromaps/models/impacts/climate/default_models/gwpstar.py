"""GWP* climate model."""

from pathlib import Path
from typing import ClassVar

from aeromaps.models.impacts.climate.model_configuration.model_configuration import (
    ClimateModelConfiguration,
)
from aeromaps.utils.yaml import read_yaml_file


DATA_DIR = (
    Path(__file__).parents[4]
    / "resources"
    / "data"
    / "default_climate_models"
    / "climate_model_gwpstar.yaml"
)

data = read_yaml_file(str(DATA_DIR))


class GWPStarModelSettings(ClimateModelConfiguration):
    """GWP* climate model settings."""

    climate_model: str = "GWP*"

    _default_settings: ClassVar[dict] = data
