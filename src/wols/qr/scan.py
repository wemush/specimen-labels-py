"""QR code scanning functionality."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from wols.core.parse import parse_compact_url, parse_specimen
from wols.exceptions import WolsParseError

if TYPE_CHECKING:
    from wols.models.specimen import Specimen, SpecimenRef


# Package-manager library directories that macOS's ctypes.util.find_library
# does not search (it only checks DYLD_* paths, ~/lib, /usr/local/lib, /usr/lib).
_MACOS_ZBAR_DIRS = ("/opt/homebrew/lib", "/usr/local/lib", "/opt/local/lib")


def _patch_zbar_lookup() -> None:
    """Let pyzbar find a Homebrew/MacPorts zbar on macOS without DYLD_LIBRARY_PATH."""
    import sys

    if sys.platform != "darwin":
        return

    try:
        from pyzbar import zbar_library  # type: ignore[import-untyped]
    except ImportError:
        return

    original = zbar_library.find_library
    if getattr(original, "_wols_patched", False):
        return

    def find_library(name: str) -> str | None:
        found: str | None = original(name)
        if found or name != "zbar":
            return found
        for directory in _MACOS_ZBAR_DIRS:
            candidate = Path(directory) / "libzbar.dylib"
            if candidate.exists():
                return str(candidate)
        return None

    find_library._wols_patched = True  # type: ignore[attr-defined]
    zbar_library.find_library = find_library


def scan_qr(
    image: bytes | str | Path,
) -> Specimen | SpecimenRef:
    """Scan a QR code image and extract specimen data.

    Args:
        image: PNG/JPEG bytes, file path, or Path object.

    Returns:
        Specimen (if embedded format) or SpecimenRef (if compact URL).

    Raises:
        WolsParseError: If QR code cannot be decoded or contains invalid data.
        ImportError: If pyzbar/pillow not installed.

    Example:
        >>> result = scan_qr("label.png")
        >>> if isinstance(result, Specimen):
        ...     print(f"Full specimen: {result.species}")
        >>> else:
        ...     print(f"Reference: {result.id}")
    """
    import importlib.util

    if (
        importlib.util.find_spec("PIL") is None
        or importlib.util.find_spec("pyzbar") is None
    ):
        raise ImportError(
            "QR scanning module not installed. Install with: pip install wols\\[qr]"
        )

    from PIL import Image

    _patch_zbar_lookup()

    try:
        from pyzbar import pyzbar  # type: ignore[import-untyped,unused-ignore]
    except ImportError as e:
        # pyzbar is installed but cannot load the native zbar shared library.
        raise ImportError(
            "QR scanning needs the zbar system library, which pyzbar could not "
            "find. Install it (macOS: brew install zbar; Debian/Ubuntu: "
            "apt install libzbar0)."
        ) from e

    # Load image
    if isinstance(image, bytes):
        import io

        img = Image.open(io.BytesIO(image))
    elif isinstance(image, (str, Path)):
        try:
            img = Image.open(image)
        except FileNotFoundError as e:
            raise WolsParseError(
                message=f"Image file not found: {image}",
                code="FILE_NOT_FOUND",
            ) from e
        except Exception as e:
            raise WolsParseError(
                message=f"Failed to open image: {e}",
                code="IMAGE_ERROR",
            ) from e
    else:
        raise WolsParseError(
            message=f"Invalid image type: {type(image).__name__}",
            code="INVALID_TYPE",
        )

    # Decode QR codes
    decoded = pyzbar.decode(img)

    if not decoded:
        raise WolsParseError(
            message="No QR code found in image",
            code="NO_QR_FOUND",
        )

    # Get the first QR code's data
    qr_data = decoded[0].data.decode("utf-8")

    # Determine format and parse
    # Check for all valid URL schemes: wemush://, web+wemush://, https://
    if (
        qr_data.startswith("wemush://")
        or qr_data.startswith("web+wemush://")
        or qr_data.startswith("https://")
    ):
        # Compact URL format
        return parse_compact_url(qr_data)
    elif qr_data.startswith("{"):
        # JSON format
        return parse_specimen(qr_data)
    else:
        raise WolsParseError(
            message=f"Unknown QR data format: {qr_data[:50]}...",
            code="INVALID_FORMAT",
            input=qr_data,
        )
