"""Test the process configuration."""

from pathlib import Path

from pydantic import ValidationError
import pytest

from aeromaps.process_configuration.process_configuration import AeroMAPSProcessConfiguration


@pytest.mark.parametrize("block", ["markets", "fleet_push"])
def test_error_when_always_read_model_block_is_null(block):
    """Test that the model blocks the process always reads cannot be deactivated with null."""
    with pytest.raises(ValidationError, match=rf"models\.{block}"):
        AeroMAPSProcessConfiguration(models={block: None})


def test_configuration_from_yaml():
    file = Path(__file__).parents[1] / "tested_configs" / "config_basic.yaml"

    config = AeroMAPSProcessConfiguration.from_yaml(file)

    assert isinstance(config, AeroMAPSProcessConfiguration)
