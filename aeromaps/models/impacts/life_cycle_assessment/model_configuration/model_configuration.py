"""Life Cycle assessment model configuration."""

from pathlib import Path

from pydantic import field_validator

from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class LifeCycleAssessmentModelConfiguration(BaseProcessConfiguration):
    """Life cycle assessment model configuration."""

    lca_model_data_file: Path | str | None = "./default_lca/default_lca_model.json"
    """The the life cycle assessment model data file path of the process, either relative or absolute.
    
    The file must be either a .json, .yaml/.yml or a .pkl file.
    """

    split_by: str | None = "phase"
    """Optional grouping of results. Axis to split the life cycle assessment results by."""

    methods: list[str] | None = None
    """Optional impact assessment methods."""

    @field_validator("lca_model_data_file", mode="before")
    @classmethod
    def validate_model_data_file(cls, value: str | Path | None) -> str | Path | None:
        """Validate that the model data file is correct."""

        if value:
            path = Path(value)
            suffix = path.suffix.lower()
            if suffix and suffix not in [".json", ".yaml", ".yml", ".pkl"]:
                raise ValueError(
                    f"LCA model file must be either a .json (default LCA model), a "
                    f".yaml/.yml (custom LCA model) or a .pkl file. Got a {suffix} file instead."
                )

        return value
