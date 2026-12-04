"""cb_core.furbots: v1's ignore list and key (R5)."""

from __future__ import annotations

import pytest

from cb_core import furbots


@pytest.mark.parametrize(
    "text", ["/FFPost", "/FFPOST", "/ffpost", "/pelucia", "/ffpost@SomeBot hi"]
)
def test_listed_commands_are_ignored_case_insensitively(text: str) -> None:
    assert furbots.is_furbots_command(text)


@pytest.mark.parametrize("text", ["/random", "/commands", "/ship", "/roll", "/Random 5"])
def test_alias_colliding_commands_are_exempt(text: str) -> None:
    assert not furbots.is_furbots_command(text)


def test_the_four_collisions_really_are_in_the_list() -> None:
    for cmd in ("/random", "/commands", "/ship", "/roll"):
        assert cmd in furbots.furbots_commands()


def test_at_entries_never_match_v1s_key() -> None:
    assert "/grow@growlegbot" in furbots.furbots_commands()
    assert not furbots.is_furbots_command("/grow@growlegbot")
    assert not furbots.is_furbots_command("/grow")


@pytest.mark.parametrize("text", ["", "hello", "ffpost", "/notinthelist"])
def test_non_matches(text: str) -> None:
    assert not furbots.is_furbots_command(text)


def test_data_file_ships_in_package_data() -> None:
    import tomllib
    from pathlib import Path

    toml = Path(furbots.__file__).parents[2] / "pyproject.toml"
    data = tomllib.loads(toml.read_text())
    assert data["tool"]["setuptools"]["package-data"]["cb_core.asset_data.furbots"] == ["*.txt"]
