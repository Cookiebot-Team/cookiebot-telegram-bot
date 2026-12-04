"""FurBots ignore routing (R5): the filter honours `allow_furbots`."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from cb_gateway.handlers import furbots as fb


def _msg(text: str) -> SimpleNamespace:
    return SimpleNamespace(text=text, chat=SimpleNamespace(id=-100))


def _config(monkeypatch: pytest.MonkeyPatch, allow: bool) -> None:
    async def fake(_gid: int) -> SimpleNamespace:
        return SimpleNamespace(allow_furbots=allow)

    monkeypatch.setattr(fb.group_config, "get_config", fake)


@pytest.mark.parametrize("text", ["/FFPost", "/FFPOST", "/pelucia"])
async def test_listed_command_is_consumed_when_allowed(
    monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    _config(monkeypatch, True)
    assert await fb.FurBotsCommand()(_msg(text)) is True


@pytest.mark.parametrize("text", ["/random", "/commands", "/ship", "/roll", "/grow@growlegbot"])
async def test_exempt_and_at_commands_still_flow_on(
    monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    _config(monkeypatch, True)
    assert await fb.FurBotsCommand()(_msg(text)) is False


async def test_allow_furbots_false_keeps_todays_behaviour(monkeypatch: pytest.MonkeyPatch) -> None:
    _config(monkeypatch, False)
    assert await fb.FurBotsCommand()(_msg("/FFPost")) is False


def test_router_is_registered_before_custom_command_and_image_search() -> None:
    """Read off the source, not `build_router()`: the routers are module-level
    singletons, so a second build in one interpreter raises `Router is already
    attached` (same reasoning as `test_postgetter`'s ordering test)."""
    import inspect

    from cb_gateway.handlers import build_router

    source = inspect.getsource(build_router)
    furbots = source.index("include_router(furbots.router)")
    custom = source.index("include_router(custom_command.router)")
    search = source.index("include_router(image_search.router)")
    assert furbots < custom < search
