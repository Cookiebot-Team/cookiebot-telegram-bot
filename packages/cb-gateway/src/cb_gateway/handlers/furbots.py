"""FurBots command ignore — routing only (platform_v1_sync_2026_12 R5).

In a group with `allow_furbots` on, a command listed in v1's
`FurBots_functions.txt` is consumed silently, so neither `custom_command` nor
`image_search`'s catch-all answers it. The list and the key logic live in
`cb_core.furbots`. Registered immediately before `custom_command`: every real
command router is above it, and the alias exemption in
`is_furbots_command` keeps the four colliding commands handled regardless.
"""

from __future__ import annotations

from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import BaseFilter
from aiogram.types import Message

from cb_core import group_config
from cb_core.furbots import is_furbots_command

router = Router(name="furbots")


class FurBotsCommand(BaseFilter):
    """True for a listed command in a group that has `allow_furbots` on."""

    async def __call__(self, message: Message) -> bool:
        if not is_furbots_command(message.text or ""):
            return False
        config = await group_config.get_config(message.chat.id)
        return bool(config.allow_furbots)


@router.message(F.chat.type != ChatType.PRIVATE, F.text.startswith("/"), FurBotsCommand())
async def ignore_furbots_command(message: Message) -> None:
    """Deliberately silent: another bot in the group owns this command."""
    return


__all__ = ["FurBotsCommand", "ignore_furbots_command", "router"]
