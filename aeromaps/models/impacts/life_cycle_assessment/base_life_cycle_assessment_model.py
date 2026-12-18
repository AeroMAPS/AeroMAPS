"""Base class for the life cycle assessment models."""

from abc import abstractmethod
from typing import Any
import warnings

import numpy as np
import pandas as pd
import xarray as xr

from aeromaps.models.base import AeroMAPSModel, aeromaps_interpolation_function
from aeromaps.models.impacts.life_cycle_assessment.utils.functions import (
    compute_param_length,
    is_not_nan,
    tuple_to_varname,
)

# Constants
KEY_YEAR = "year"


class BaseLifeCycleAssessmentModel(AeroMAPSModel):
    """Base class for the Life cycle assessment (LCA) model classes.

    To create a child class the user must define:
    :meth: `_load_models_and_methods`,
    :meth:`_get_axis_keys`,
    :meth:`_load_parameters_names`,
    :meth:`_get_lca_algebraic_results`,
    :meth:`_get_model_mapping`,
    :meth: `_get_method_units`,
    :meth:`_get_parameter_default_value`,
    :attr:`model_key`,
    :attr:`DEFAULT_AXIS`.
    """

    DEFAULT_AXIS: str | None
    """The default axis key."""

    model_key: str
    """The key of the model."""

    def __init__(
        self,
        name: str = "life_cycle_assessment",
        model_file: str = None,
        split_by: str = None,
        *args,
        **kwargs,
    ):
        super().__init__(
            name=name,
            model_type="custom",
            *args,
            **kwargs,
        )
        self.axis = split_by or self.DEFAULT_AXIS
        self.model, self.methods = self._load_model_and_methods(model_file)
        self.axis_keys = self._get_axis_keys()

        self.params_names = self._load_parameter_names()

        # Initialize empty xarray to store results after compute
        self.xarray_lca = xr.DataArray()

        # --- Add LCA parameters as inputs of this AeroMAPSModel ---
        self._skip_data_type_validation = True  # see aeromaps/core/gemseo.py
        self.input_names = []
        self.output_names = []

        for x in self.params_names:
            # Years of simulation are directly taken from AeroMAPS timeline and not as an input parameter
            if x == KEY_YEAR:
                continue

            self.input_names.append(x)
            self.input_names.append(x + "_reference_years")
            self.input_names.append(x + "_reference_years_values")

            self.default_input_data[x] = np.nan
            self.default_input_data[x + "_reference_years"] = np.nan
            self.default_input_data[x + "_reference_years_values"] = np.nan

        # --- Add LCA impact categories the outputs to the AeroMAPSModel ---
        if self.axis_keys:
            for method in self.methods:
                for phase in self.axis_keys:
                    method_with_axis = method + (phase,)
                    self.output_names.append(tuple_to_varname(method_with_axis))
                # Also add total over all axes
                self.output_names.append(tuple_to_varname(method))
        else:
            for method in self.methods:
                self.output_names.append(tuple_to_varname(method))

    def compute(self, input_data) -> dict:
        """
        Compute LCA impacts for the given input parameters.

        Parameters
        ----------
        input_data : dict
            Dictionary containing values for LCA parameters.

        Returns
        -------
        dict
            Dictionary containing computed LCA impacts as pd.Series (one per impact category).
        """
        # --- Assign values to parameters ---
        params_dict = self._get_param_values(input_data)

        # --- Calculate impacts for all parameters at once ---
        res = self._multi_lca_algebraic(**params_dict)

        # --- Store xarray to enable user to access data after process calculation ---
        res["params"] = params_dict[KEY_YEAR]  # replace param index by actual years
        res = res.rename({"params": KEY_YEAR})  # rename 'params' dimension to 'year'
        self.xarray_lca = res

        # --- Convert xarray to pd.Series to enable connection with other models ---
        output_data = self._convert_xarray_to_series(res)
        self._store_outputs(output_data)

        return output_data

    def _get_param_values(self, input_data: dict[str, Any]) -> dict:
        """
        Extract LCA parameter values from input_data, handling different formats
        and interpolation from reference years/values if needed.

        Parameters
        ----------
        input_data : dict
            Dictionary containing values for LCA parameters.

        Returns
        -------
        dict
            Dictionary of parameter names (LCA-compliant) and their corresponding values for the simulation period.
        """
        params_dict = {}

        for name in self.params_names:
            # --- Year parameter is obtained from AeroMAPS timeline ---
            if name == KEY_YEAR:
                # params_dict[name] = list(range(self.prospection_start_year, self.end_year + 1))
                # replace by self.data["years"]["prospective_years"] ?
                params_dict[name] = self.years
                continue

            if self._should_skip_parameter(name, input_data):
                continue

            # --- Parameter provided directly (either single value or list of values) ---
            input_value = input_data[name]
            has_direct_value = is_not_nan(input_value)
            reference_years = input_data[name + "_reference_years"]
            reference_values = input_data[name + "_reference_years_values"]
            has_reference_values = is_not_nan(reference_years) and is_not_nan(reference_values)

            if has_direct_value:
                params_dict[name] = self._process_parameter_input_value(name, input_value)

            # --- Parameter value not provided directly, try to interpolate from parameters.json ---
            elif has_reference_values:
                param_values = aeromaps_interpolation_function(
                    self,
                    input_data[name + "_reference_years"],
                    input_data[name + "_reference_years_values"],
                    model_name=self.name,
                )
                # param_values = param_values.loc[self.prospection_start_year:self.end_year].values
                params_dict[name] = np.nan_to_num(param_values)

            # --- Parameter value not provided, use default value from LCA model ---
            else:
                default_val = self._get_parameter_default_value(name)
                warnings.warn(
                    f'Value for LCA parameter "{name}" is not provided. Default value {default_val} will be used.'
                )
                params_dict[name] = default_val

            # --- Warn if both direct value and reference years/values were provided ---
            if has_direct_value and has_reference_values:
                warnings.warn(
                    f"Both direct value and reference years/values provided for parameter "
                    f'"{name}". Direct value will be used.'
                )

        return params_dict

    def _should_skip_parameter(self, name, input_data):
        """Whether a parameter should be skipped.

        To be overwritten by children classes if needed.
        """
        return False

    def _process_parameter_input_value(self, name: str, input_value):
        """Process the parameter value to recover it."""

        if isinstance(input_value, (str, float, int)):
            return input_value

        if isinstance(input_value, (list, np.ndarray, pd.Series)):
            input_length = len(input_value)
            years_length = len(self.years)

            if input_length < years_length:
                raise ValueError(
                    f"Parameter '{name}' has not enough values for "
                    f"the simulation period {self.historic_start_year} "
                    f"- {self.end_year}."
                )

            if input_length == 1:
                return input_value.iloc[0] if isinstance(input_value, pd.Series) else input_value[0]

            if input_length > years_length:
                if isinstance(input_value, pd.Series):
                    input_value = input_value.reindex(self.years)
                else:
                    n = input_length - years_length

                    input_value = (
                        input_value[-years_length:] if years_length > 0 else input_value[:0]
                    )

                    warnings.warn(
                        f"Too many values for parameter {name}: first {n} values will be dropped."
                    )

            return np.nan_to_num(input_value)

        raise TypeError(f"Parameter '{name}' has unsupported type {type(input_value)}.")

    def _convert_xarray_to_series(self, res: xr.DataArray) -> dict:
        """
        Convert xarray DataArray to dictionary of pd.Series

        Parameters
        ----------
        res : xr.DataArray
            The xarray DataArray containing LCA results.

        Returns
        -------
        dict
            Dictionary of pd.Series for each impact category.
        """
        output_data = {}

        if self.axis_keys:
            for method in res.coords["impacts"].values:
                for phase in res.coords["axis"].values:
                    method_with_axis = method + (phase,)
                    value = res.sel(systems=self.model_key, impacts=method, axis=phase).to_series()
                    value = value.reindex(range(self.historic_start_year, self.end_year + 1))
                    output_data[tuple_to_varname(method_with_axis)] = value
                # Also add total over all axes
                value = res.sel(systems=self.model_key, impacts=method).sum(dim="axis").to_series()
                value = value.reindex(range(self.historic_start_year, self.end_year + 1))
                output_data[tuple_to_varname(method)] = value
        else:
            for method in res.coords["impacts"].values:
                value = res.sel(systems=self.model_key, impacts=method).to_series()
                value = value.reindex(range(self.historic_start_year, self.end_year + 1))
                output_data[tuple_to_varname(method)] = value

        return output_data

    def _multi_lca_algebraic(self, **params):
        """Main parametric LCIA method."""
        axis_keys = self.axis_keys
        methods = self.methods
        models = self._get_model_mapping
        param_length = compute_param_length(params)

        out = self._get_lca_algebraic_results(models, methods, param_length, self.axis, **params)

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
        for method in methods:
            units_attr[method] = self._get_method_units(method)
        res.coords["impacts"].attrs["units"] = units_attr

        return res

    # TODO: Improve docstring.
    @abstractmethod
    def _get_lca_algebraic_results(self, models: dict, methods, param_length: int, axis, **params):
        """Get the results from the corresponding lca algebraic results method.

        Abstract: method: The user must implement this method in their concrete classes.
        The method must return an array with the corresponding outputs.

        Returns the output array of the method.
        """

    @abstractmethod
    def _load_model_and_methods(self, configuration_file: str) -> tuple[Any, Any]:
        """Load the concrete class corresponding model and LCA methods.

        Abstract method. The user must implement this method in their concrete classes.
        The method must return the model and the methods. for the LCA model class.

        Returns:
            The LCA model and the LCA methods.
        """

    @abstractmethod
    def _load_parameter_names(self) -> list[str]:
        """Load the parameter names.

        Abstract method. The user must implement this method in their concrete classes.
        The method must return a list of parameter names.

        Returns:
            The list of parameter names.
        """

    @abstractmethod
    def _get_axis_keys(self) -> list[str] | None:
        """Get the axis keys if any.

        Returns:
            The list of axis keys or None.
        """

    @abstractmethod
    def _get_parameter_default_value(self, parameter_name: str):
        """Get the default value of a parameter.

        Abstract method. The user must implement this method in their concrete classes.
        The method must return the default value of the  given parameter.

        Returns:
            The default value of the given parameter.
        """

    @property
    @abstractmethod
    def _get_model_mapping(self):
        """Return the mapping of the models.

        Abstract method. The user must implement this method in their concrete classes.
        The method must return the mapping of the models
        """

    # TODO: improve docstring
    @abstractmethod
    def _get_method_units(self, method):
        """Get the units from the given method.

        Abstract method. The user must implement this method in their concrete classes.
        The method must return
        """
