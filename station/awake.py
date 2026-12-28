"""Keep the main laptop and its screen awake while Kumark runs.

Other computers on the Wi-Fi lose Kumark if the main laptop sleeps, so while
the server runs it asks Windows not to sleep or turn the screen off. Windows
goes back to its normal power settings as soon as Kumark closes. Closing the
lid still follows the laptop's own lid setting.
"""
from __future__ import annotations

import sys

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_DISPLAY_REQUIRED = 0x00000002


def keep_awake(on: bool = True) -> bool:
    """True if Windows accepted the request. Does nothing on other systems."""
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        flags = ES_CONTINUOUS | (ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED if on else 0)
        return bool(ctypes.windll.kernel32.SetThreadExecutionState(flags))
    except (AttributeError, OSError):
        return False
