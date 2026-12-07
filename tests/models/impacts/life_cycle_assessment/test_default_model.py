"""DEfault LCA model tests."""

from pathlib import Path

from aeromaps.models.impacts.life_cycle_assessment.life_cycle_assessment_default import (
    LifeCycleAssessmentDefault,
)


default_data_file = Path(__file__).parent / "reference_data" / "default_lca_model.json"


def test_model_instantiation():
    """Test that the model can be instantiated."""

    LifeCycleAssessmentDefault(json_file=default_data_file, name="life_cycle_assessment")
