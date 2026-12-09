"""AeroMAPS process base configuration model."""

from __future__ import annotations
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from aeromaps.utils.yaml import read_yaml_file


class BaseProcessConfiguration(BaseModel):
    """Base data model for `AeroMAPSProcess`' configuration."""

    model_config = ConfigDict(
        extra="forbid", validate_assignment=True, use_attribute_docstrings=True
    )

    @classmethod
    def from_yaml(cls, file: Path | str) -> BaseProcessConfiguration:
        """Create an instance of a model from a file."""
        return cls(**read_yaml_file(file))
