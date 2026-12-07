"""Life cycle assessment model configuration tests."""

import pytest

from aeromaps.models.impacts.life_cycle_assessment.model_configuration.model_configuration import (
    LifeCycleAssessmentModelConfiguration,
)


@pytest.mark.parametrize("suffix", [".csv", ".yml", ".json"])
def test_error_with_wrong_file_format(suffix):
    """Test that an error is raise only when passing a wrong file format to the configuration."""
    file = "file" + suffix
    if suffix == ".csv":
        with pytest.raises(match="LCA model file must be either a"):
            LifeCycleAssessmentModelConfiguration(lca_model_data_file=file)
    else:
        LifeCycleAssessmentModelConfiguration(lca_model_data_file=file)
