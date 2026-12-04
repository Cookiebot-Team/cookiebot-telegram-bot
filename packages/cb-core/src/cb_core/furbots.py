"""FurBots command ignore (platform_v1_sync_2026_12 R5).

v1 (`COOKIEBOT.py`) drops a group command whose key
`text.lower().split()[0].split('@')[0]` is in `Static/FurBots_functions.txt`
when the group's `furbots` setting is on, so Cookiebot stays silent for
commands another bot in the group owns.

Deliberate deviation from v1: a command that resolves through
`textmatch.COMMAND_ALIASES` (today `/random`, `/commands`, `/ship`, `/roll`
collide with the list) is still handled. List entries containing `@` can never
equal v1's key (it strips everything from the `@`), so they never match here
either.
"""

from __future__ import annotations

from functools import lru_cache
from importlib import resources

from cb_core.textmatch import COMMAND_ALIASES

_DATA_PACKAGE = "cb_core.asset_data.furbots"
_FILE = "FurBots_functions.txt"


@lru_cache(maxsize=1)
def furbots_commands() -> frozenset[str]:
    """The lowercased, stripped, non-empty lines of v1's list."""
    raw = resources.files(_DATA_PACKAGE).joinpath(_FILE).read_text(encoding="utf-8")
    return frozenset(line.strip().lower() for line in raw.splitlines() if line.strip())


def command_key(text: str) -> str:
    """v1's key: `text.lower().split()[0].split('@')[0]` (empty for no text)."""
    tokens = text.lower().split()
    return tokens[0].split("@")[0] if tokens else ""


def is_furbots_command(text: str) -> bool:
    """True when v2 must stay silent for `text` in an `allow_furbots` group."""
    key = command_key(text)
    if not key.startswith("/") or key not in furbots_commands():
        return False
    return key[1:] not in COMMAND_ALIASES


__all__ = ["command_key", "furbots_commands", "is_furbots_command"]
