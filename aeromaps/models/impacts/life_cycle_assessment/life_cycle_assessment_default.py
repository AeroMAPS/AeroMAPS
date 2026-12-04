"""
Default model for Life Cycle Assessment (LCA) of air transportation systems
"""

# AeroMAPS imports

import ast
import logging

import numpy as np
import xarray as xr
from aeromaps.models.impacts.life_cycle_assessment.base_life_cycle_assessment_model import (
    BaseLifeCycleAssessmentModel,
)
from aeromaps.models.impacts.life_cycle_assessment.io.common import Model, TOTAL_AXIS_KEY
from aeromaps.models.impacts.life_cycle_assessment.utils.functions import compute_param_length


# Constants
KEY_YEAR = "year"
KEY_METHOD = "method"
KEY_MODEL = "model"


class LifeCycleAssessmentDefault(BaseLifeCycleAssessmentModel):
    """
    Model to load LCA pre-compiled expressions from a JSON file.
    Compared to the LifeCycleAssessmentCustom model, this model does not require the user to install LCA-specific
    packages and is disconnected from the ecoinvent database. It is therefore easier to use and deploy, but less
    flexible as the user cannot modify the LCA model structure.

    Parameters
    ----------
    name : str, optional
        Name of the model instance.
    json_file : str
        Path to the JSON file containing the pre-compiled LCA model.
    split_by : str, optional
        Axis to split the results by (e.g., "phase"). If None, total results are provided.

    Attributes
    ----------
    model : Model
        The LCA model loaded from the JSON file.
    methods : List[tuple]
        List of impact assessment methods available in the model.
    axis_keys : List[str] or None
        List of keys for the specified axis, if applicable.
    params_names : List[str]
        List of parameter names required by the LCA model.
    xarray_lca : xr.DataArray
        Xarray DataArray storing the LCA results after computation.
    """

    def __init__(
        self,
        json_file: str,
        name: str = "life_cycle_assessment_default",
        split_by: str = None,
        methods: list = None,
        *args,
        **kwargs,
    ):
        self._methods_list = methods
        self.DEFAULT_AXIS = TOTAL_AXIS_KEY
        self.model_key = KEY_MODEL

        super().__init__(
            name=name,
            model_file=json_file,
            split_by=split_by,
            *args,
            **kwargs,
        )

    def _load_model_and_methods(self, configuration_file):
        """Load the life cycle assessment model and the methods.

        Uses pre-compiled expressions from a JSON file.

        Args:
            configuration_file: The JSON inputs file.
        Returns:
            The model and the methods.
        """
        logging.info("===== LCA Default Model Import =====")
        model = Model.from_file(
            configuration_file, axis=self.axis, methods=self._methods_list, progress_bar=True
        )
        methods = [ast.literal_eval(s) for s in model.impacts.keys()]

        return model, methods

    def _get_axis_keys(self):
        expr = self.model.expressions[self.axis][str(self.methods[0])].expr
        if isinstance(expr, dict):
            return list(expr.keys())

    def _load_parameter_names(self):
        params = list(self.model.params.keys())
        logging.info("====================================")
        return params

    def _get_parameter_default_value(self, parameter_name):
        return self.model.params[parameter_name].default

    # TODO: abstract method
    def _multi_lca_algebraic(self, **params):
        """
        Main parametric LCIA method using pre-compiled expressions from JSON file.

        Parameters
        ----------
        params : Dict[str,ListOrScalar]
                 You should provide named values of all the parameters declared
                 in the model. Values can be single value or list of samples, all of the same size

        Return
        ------
        lca : 3 or 4 dimension xarray of lca results, with dims=("systems", "impacts", "axis" (optional), "params"]
        """

        models = {KEY_MODEL: self.model}
        methods = self.methods
        param_length = compute_param_length(params)
        out = np.empty((len(models), len(methods), param_length))
        axis = self.axis
        axis_keys = self.axis_keys

        for imodel, (model_name, model) in enumerate(models.items()):
            expr = model.expressions[axis][str(methods[0])].expr
            if isinstance(expr, dict):
                axis_keys = expr.keys()
                out = np.expand_dims(out, axis=-2)
                out = np.repeat(out, len(axis_keys), axis=-2)
            for imethod, method in enumerate(methods):
                result_dict, _ = model.evaluate(str(method), axis=axis, **params)
                if isinstance(result_dict, dict):
                    # result_dict = normalize_result_dict(result_dict, param_length)
                    for iaxis, ax in enumerate(axis_keys):
                        out[imodel, imethod, iaxis, :] = result_dict[
                            ax
                        ]  # np.array(list(result_dict.values()), dtype=float)
                else:
                    out[imodel, imethod, :] = result_dict

        if axis_keys:
            res = xr.DataArray(
                out,
                name="lca",
                coords=[
                    ("systems", np.fromiter((m for m in models.keys()), dtype="O")),
                    ("impacts", np.fromiter(methods, dtype="O")),
                    ("axis", np.fromiter(axis_keys, dtype="O")),
                    ("params", list(range(param_length))),
                ],
            )
        else:
            res = xr.DataArray(
                out,
                name="lca",
                coords=[
                    ("systems", np.fromiter((m for m in models.keys()), dtype="O")),
                    ("impacts", np.fromiter(methods, dtype="O")),
                    ("params", list(range(param_length))),
                ],
            )

        # Add units in metadata
        units_attr = res.coords["impacts"].attrs.get("units", {})
        for imethod, method in enumerate(methods):
            units_attr[method] = self.model.impacts[str(method)].unit
        res.coords["impacts"].attrs["units"] = units_attr

        return res
