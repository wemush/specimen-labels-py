"""WOLS constants and configuration values.

Contains species codes, stage codes, and JSON-LD context definitions.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

# WOLS specification version
WOLS_VERSION = "1.5.0"

# Label versions this library reads without a version warning. 1.4.0 changes
# no wire format: it adds signatures, which this library verifies, so 1.3.0
# labels read the same way. 1.3.1 was never released (its release candidate
# shipped as part of 1.4.0). 1.5.0 adds optional members, which this library
# reads, writes back and validates; its release candidates (1.5.0-rc.1 and
# 1.5.0-rc.2) are kept so labels written with them read without a warning.
# New labels are written as WOLS_VERSION.
SUPPORTED_VERSIONS: frozenset[str] = frozenset(
    {"1.3.0", "1.4.0", "1.5.0-rc.1", "1.5.0-rc.2", "1.5.0"}
)

# JSON-LD context URL
WOLS_CONTEXT = "https://wemush.com/wols/v1"

# ID prefix for specimen identifiers
ID_PREFIX = "wemush"


class UrlScheme(str, Enum):
    """URL scheme options for compact URLs.

    Attributes:
        WEMUSH: Native app scheme (wemush://) - for native mobile apps.
        WEB_WEMUSH: PWA-compatible scheme (web+wemush://) - for Progressive Web Apps.
        HTTPS: Universal web scheme - works everywhere, requires backend.
    """

    WEMUSH = "wemush"
    WEB_WEMUSH = "web+wemush"
    HTTPS = "https"


# Type alias for URL scheme literals
UrlSchemeLiteral = Literal["wemush", "web+wemush", "https"]

# Default URL scheme
DEFAULT_URL_SCHEME: UrlScheme = UrlScheme.WEB_WEMUSH

# Default base URL for HTTPS scheme (can be overridden)
DEFAULT_HTTPS_BASE_URL = "https://wemush.com/s"

# All valid URL schemes for parsing (we accept any of these)
VALID_URL_SCHEMES = frozenset({"wemush", "web+wemush", "https"})

# Species codes for compact URL format: the WOLS 1.5 Species Code Registry
# (registries/species-codes.json in wemush/open-standard). The registry is
# append-only, so a code never changes meaning. Generators write these codes.
SPECIES_CODES: dict[str, str] = {
    "POSTR": "Pleurotus ostreatus",
    "PCITRI": "Pleurotus citrinopileatus",
    "PDJAR": "Pleurotus djamor",
    "PERYN": "Pleurotus eryngii",
    "HERIN": "Hericium erinaceus",
    "GLUCI": "Ganoderma lucidum",
    "LPUDE": "Laetiporus pudens",
    "LLENC": "Lentinula edodes",
    "APOLY": "Agrocybe polyphylla",
    "STRUG": "Stropharia rugosoannulata",
    "PPULM": "Pleurotus pulmonarius",
    "GAPPL": "Ganoderma applanatum",
    "HCORA": "Hericium coralloides",
    "FVELU": "Flammulina velutipes",
    "ABISP": "Agaricus bisporus",
    "AARVE": "Agaricus arvensis",
    "PCUBE": "Psilocybe cubensis",
    "CMILI": "Cordyceps militaris",
    "TVERS": "Trametes versicolor",
    "GFRON": "Grifola frondosa",
    "LSULP": "Laetiporus sulphureus",
    "CAEGE": "Cyclocybe aegerita",
    "PNAME": "Pholiota nameko",
    "HTESS": "Hypsizygus tessellatus",
    "CCOMA": "Coprinus comatus",
    "AMELL": "Armillaria mellea",
    "MESCU": "Morchella esculenta",
}

# Two-letter codes that wols releases before 1.5 wrote. WOLS 1.5 keeps them as
# legacy codes: decoders still read them (with a warning), generators never
# write them, and the table is frozen.
LEGACY_SPECIES_CODES: dict[str, str] = {
    "PO": "Pleurotus ostreatus",
    "PE": "Pleurotus eryngii",
    "PC": "Pleurotus citrinopileatus",
    "PP": "Pleurotus pulmonarius",
    "GL": "Ganoderma lucidum",
    "GA": "Ganoderma applanatum",
    "LE": "Lentinula edodes",
    "HE": "Hericium erinaceus",
    "HC": "Hericium coralloides",
    "FL": "Flammulina velutipes",
    "AB": "Agaricus bisporus",
    "AA": "Agaricus arvensis",
    "PS": "Psilocybe cubensis",
    "CA": "Cordyceps militaris",
    "TA": "Trametes versicolor",
    "GF": "Grifola frondosa",
    "LP": "Laetiporus sulphureus",
    "CM": "Cyclocybe aegerita",
    "ST": "Stropharia rugosoannulata",
    "PH": "Pholiota nameko",
    "HY": "Hypsizygus tessellatus",
    "CO": "Coprinus comatus",
    "AM": "Armillaria mellea",
    "MO": "Morchella esculenta",
}

# Reverse mapping: scientific name to registered code
SPECIES_NAMES: dict[str, str] = {v: k for k, v in SPECIES_CODES.items()}

# Stage codes for compact URL format (v1.2.0 - 7 stages)
STAGE_CODES: dict[str, str] = {
    "INO": "INOCULATION",
    "INC": "INCUBATION",  # NEW v1.2.0
    "COL": "COLONIZATION",
    "PRI": "PRIMORDIA",  # NEW v1.2.0
    "FRU": "FRUITING",
    "SEN": "SENESCENCE",  # NEW v1.2.0
    "HAR": "HARVEST",
}

# Reverse mapping: stage name to code
STAGE_NAMES: dict[str, str] = {v: k for k, v in STAGE_CODES.items()}
