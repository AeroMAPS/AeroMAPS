"""Base settings for the different climate models' species."""

from aeromaps.process_configuration.base_process_configuration import BaseProcessConfiguration


class BaseSpeciesSettings(BaseProcessConfiguration):
    """Base class for climate model's species settings."""

    ratio_erf_rf: float

    sensitivity_rf: float | None = None

    efficacy_erf: float | None = None


class NoxCH4DecreaseInducedSettings(BaseSpeciesSettings):
    """The settings for the NOx - CH4 decrease and induced."""

    ch4_loss_per_nox: float | None = None
    """Settings for the amount of CH4 loss per NOx"""


SPECIES_SETTINGS_MODELS = {
    "NOx - CH4 decrease and induced": NoxCH4DecreaseInducedSettings,
}
