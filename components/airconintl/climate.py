# Deprecated: `platform: airconintl` is the old name of `platform: hisense_ac`.
#
# This shim has no C++ of its own. It loads hisense_ac and reuses its schema and
# code generation, so existing configs keep building unchanged. Switch to
# `platform: hisense_ac`; this alias will be removed in a future release.
import logging

import esphome.config_validation as cv
from esphome.components.hisense_ac import climate as hisense_ac_climate

_LOGGER = logging.getLogger(__name__)

CODEOWNERS = hisense_ac_climate.CODEOWNERS
DEPENDENCIES = hisense_ac_climate.DEPENDENCIES
AUTO_LOAD = ["hisense_ac", *hisense_ac_climate.AUTO_LOAD]


def _warn_deprecated(config):
    _LOGGER.warning(
        "'platform: airconintl' is deprecated and will be removed; "
        "use 'platform: hisense_ac' instead (same options)."
    )
    return config


CONFIG_SCHEMA = cv.All(_warn_deprecated, hisense_ac_climate.CONFIG_SCHEMA)
FINAL_VALIDATE_SCHEMA = getattr(hisense_ac_climate, "FINAL_VALIDATE_SCHEMA", None)


async def to_code(config):
    await hisense_ac_climate.to_code(config)
