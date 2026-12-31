"""Tests for the bot's commands and role handling. Nothing here contacts Discord."""

import asyncio
import logging
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import disnake
import pytest
from disnake.ext import commands

from dsubot.commands.faction import Faction, autocomplete_language
from dsubot.commands.leaderboard import Leaderboard
from dsubot.commands.title import Title
from dsubot.language_branding import language_branding, language_keys
from dsubot.title_branding import title_keys
from dsubot.utils.logging_handler import setup_bot_logging
from dsubot.utils.role_management import ensure_language_roles


class FakeRole:
    """A role with a name and color."""

    def __init__(self, name: str, color: int = 0) -> None:
        self.name = name
        self.color = disnake.Color(color)
        self.edit = AsyncMock()


class FakeMember:
    """A member that records the order of role changes."""

    def __init__(self, *roles: FakeRole) -> None:
        self.roles = list(roles)
        self.calls: list[str] = []
        self.add_error: Exception | None = None

    async def add_roles(self, *roles: FakeRole) -> None:
        if self.add_error:
            raise self.add_error
        self.calls.append("add")
        self.roles.extend(roles)

    async def remove_roles(self, *roles: FakeRole) -> None:
        self.calls.append("remove")
        self.roles = [role for role in self.roles if role not in roles]


def forbidden() -> disnake.Forbidden:
    return disnake.Forbidden(MagicMock(status=403, reason="Forbidden"), "no access")


def make_interaction(member: FakeMember, roles: list[FakeRole]) -> MagicMock:
    interaction = MagicMock()
    interaction.guild = SimpleNamespace(
        roles=roles, members=[member], get_member=lambda _id: member
    )
    interaction.response.send_message = AsyncMock()
    interaction.response.defer = AsyncMock()
    interaction.followup.send = AsyncMock()
    return interaction


def reply(interaction: MagicMock) -> str:
    interaction.response.send_message.assert_awaited_once()
    return interaction.response.send_message.await_args.args[0]


def run_faction(interaction: MagicMock, lang: str) -> None:
    cog = Faction(MagicMock())
    asyncio.run(Faction.faction.callback(cog, interaction, lang))


def run_title(interaction: MagicMock, title: str) -> None:
    cog = Title(MagicMock())
    asyncio.run(Title.title.callback(cog, interaction, title))


# --- Data sent to Discord


def test_faction_uses_autocomplete_instead_of_choices() -> None:
    option = Faction.faction.body.to_dict()["options"][0]
    assert option["autocomplete"] is True
    assert not option.get("choices")


def test_titles_fit_in_fixed_choices() -> None:
    choices = Title.title.body.to_dict()["options"][0]["choices"]
    assert len(choices) == len(title_keys) <= 25


def test_colors_are_valid_and_visible() -> None:
    for name, color in language_branding.items():
        assert f"#{color.int_value:06X}" == color.hex_code.upper(), name
        assert color.int_value != 0, f"{name}: Discord treats 0 as no color"


def contrast(first: int, second: int) -> float:
    """Return the WCAG contrast ratio between two colors, from 1 to 21."""

    def luminance(color: int) -> float:
        channels = [(color >> shift & 0xFF) / 255 for shift in (16, 8, 0)]
        red, green, blue = (
            c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            for c in channels
        )
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize(
    ("background", "minimum"),
    [
        pytest.param(0x1A1A1E, 4.5, id="Dark"),
        pytest.param(0x000000, 4.5, id="Onyx"),
        # Ash is a mid-gray. Requiring 4.5 here would wash out the brand colors.
        pytest.param(0x323339, 3.0, id="Ash"),
    ],
)
def test_colors_are_readable_on_dark_themes(background: int, minimum: float) -> None:
    unreadable = {
        name: round(contrast(color.int_value, background), 2)
        for name, color in language_branding.items()
        if contrast(color.int_value, background) < minimum
    }
    assert unreadable == {}


# --- Autocomplete


def test_autocomplete_is_limited_to_25() -> None:
    assert len(language_keys) > 25
    assert len(asyncio.run(autocomplete_language(MagicMock(), ""))) == 25


def test_autocomplete_puts_prefix_matches_first() -> None:
    result = asyncio.run(autocomplete_language(MagicMock(), " R"))
    assert result[:3] == ["R", "Ruby", "Rust"]
    assert "JavaScript" in result


def test_every_language_can_be_found() -> None:
    for lang in language_keys:
        assert lang in asyncio.run(autocomplete_language(MagicMock(), lang))


def test_disnake_can_call_autocomplete_through_the_cog() -> None:
    async def call() -> object:
        bot = commands.InteractionBot(test_guilds=[1])
        bot.add_cog(Faction(bot))
        command = bot.get_slash_command("faction")
        return await command._call_autocompleter("lang", MagicMock(), "obj")

    assert asyncio.run(call()) == ["Objective-C"]


# --- /faction and /title


def test_switching_faction_adds_before_removing() -> None:
    python, rust, other = FakeRole("Python"), FakeRole("Rust"), FakeRole("CTO")
    member = FakeMember(other, python)
    interaction = make_interaction(member, [python, rust, other])
    run_faction(interaction, "Rust")
    assert member.roles == [other, rust]
    assert member.calls == ["add", "remove"]
    assert "Welcome" in reply(interaction)


def test_picking_the_same_faction_changes_nothing() -> None:
    python = FakeRole("Python")
    member = FakeMember(python)
    interaction = make_interaction(member, [python])
    run_faction(interaction, "Python")
    assert member.calls == []
    assert "already" in reply(interaction)


def test_faction_rejects_roles_that_are_not_languages() -> None:
    cto = FakeRole("CTO")
    member = FakeMember()
    interaction = make_interaction(member, [cto])
    run_faction(interaction, "CTO")
    assert member.roles == []
    assert "don't know" in reply(interaction)


@pytest.mark.parametrize(
    ("run", "old", "new"),
    [(run_faction, "Python", "Rust"), (run_title, "QA Engineer", "Student")],
)
def test_old_role_is_kept_when_switching_fails(run, old, new) -> None:  # noqa: ANN001
    old_role, new_role = FakeRole(old), FakeRole(new)

    # The new role does not exist on the server
    member = FakeMember(old_role)
    interaction = make_interaction(member, [old_role])
    run(interaction, new)
    assert member.roles == [old_role]
    assert "not found" in reply(interaction)

    # The bot is not allowed to assign the new role
    member = FakeMember(old_role)
    member.add_error = forbidden()
    interaction = make_interaction(member, [old_role, new_role])
    run(interaction, new)
    assert member.roles == [old_role]
    assert "permission" in reply(interaction)


def test_switching_title() -> None:
    qa, student = FakeRole("QA Engineer"), FakeRole("Student")
    member = FakeMember(qa)
    interaction = make_interaction(member, [qa, student])
    run_title(interaction, "Student")
    assert member.roles == [student]


# --- Leaderboard, startup and logging


def test_leaderboard_works_with_more_than_25_languages() -> None:
    roles = [FakeRole(name) for name in language_keys]
    member = FakeMember(roles[-1])
    interaction = make_interaction(member, roles)
    asyncio.run(Leaderboard.leaderboard.callback(Leaderboard(MagicMock()), interaction))
    embed = interaction.followup.send.await_args.kwargs["embed"]
    assert len(embed.to_dict()["fields"]) == 25  # to_dict is what gets sent
    embed.check_limits()
    assert roles[-1].name in embed.fields[0].name


def test_startup_creates_missing_roles_and_fixes_colors() -> None:
    wrong = FakeRole("Python", 1)
    wrong.edit.side_effect = forbidden()  # one failure must not stop the rest
    also_wrong = FakeRole("Java", 1)
    correct = FakeRole("Go", language_branding["Go"].int_value)
    guild = SimpleNamespace(
        fetch_roles=AsyncMock(return_value=[wrong, also_wrong, correct]),
        create_role=AsyncMock(),
    )
    bot = MagicMock()
    bot.get_guild.return_value = guild
    asyncio.run(ensure_language_roles(bot, 1))

    new_color = also_wrong.edit.await_args.kwargs["color"]
    assert new_color.value == language_branding["Java"].int_value
    correct.edit.assert_not_awaited()
    created = {call.kwargs["name"] for call in guild.create_role.await_args_list}
    assert created == set(language_keys) - {"Python", "Java", "Go"}


def test_logging_does_not_show_local_variables(monkeypatch) -> None:  # noqa: ANN001
    root = logging.getLogger()
    monkeypatch.setattr(root, "handlers", [])
    setup_bot_logging()
    assert root.handlers[0].tracebacks_show_locals is False
