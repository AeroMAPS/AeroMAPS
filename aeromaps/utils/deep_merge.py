"""Utility function to deep merge dictionaries."""

from typing import Any


def deep_merge(defaults: dict[Any, Any], overrides: dict[Any, Any]) -> dict[Any, Any]:
    (
        """Deep merge dictionaries

    Args:
        defaults (dict): The base dictionary.
        overrides (dict): The dictionary to merge into the base.

    Returns:
        dict: _description_
    """
        """"""
    )
    result = defaults.copy()

    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value

    return result
