"""Life cycle assessment base class tests."""

import pytest

from aeromaps.models.impacts.life_cycle_assessment.base_life_cycle_assessment_model import (
    BaseLifeCycleAssessmentModel,
)


class DummyChildClass(BaseLifeCycleAssessmentModel):
    """Dummy child class"""

    DEFAULT_AXIS = "str"

    def _get_axis_keys(self):
        return []

    def _load_parameter_names(self):
        return ["foo", "bar"]

    def _load_model_and_methods(self, configuration_file):
        return ({}, {})

    def _get_parameter_default_value(parameter_name):
        return []

    def _multi_lca_algebraic(self, **params):
        pass


def test_error_base_class_instantiation():
    """Test that the base class cannot be instatiated."""

    with pytest.raises(
        TypeError, match="Can't instantiate abstract class BaseLifeCycleAssessmentModel"
    ):
        BaseLifeCycleAssessmentModel(model_file="file.json")


def test_concrete_class_instantiation():
    child = DummyChildClass(model_file="file.json")

    assert child.model == child.methods == {}
    assert child.params_names == ["foo", "bar"]
