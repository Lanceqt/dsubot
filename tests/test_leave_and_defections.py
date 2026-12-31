"""Tests for /leave and defection announcements. Nothing here contacts Discord."""

import asyncio
from unittest.mock import AsyncMock, MagicMock

import disnake
import pytest
from test_bot import FakeMember, FakeRole, forbidden, make_interaction, reply

from dsubot.commands.faction import Faction
from dsubot.commands.leave import Leave
from dsubot.utils import defection_announcer
from dsubot.utils.env_handler import bot_config

# --- /leave


def run_leave(interaction: MagicMock, what: str) -> None:
    asyncio.run(Leave.leave.callback(Leave(MagicMock()), interaction, what))


@pytest.mark.parametrize(
    ("what", "remaining"),
    [
        ("Faction", ["Moderator", "Student"]),
        ("Title", ["Moderator", "Rust"]),
        ("Both", ["Moderator"]),
    ],
)
def test_leave_removes_only_what_was_asked(what: str, remaining: list[str]) -> None:
    member = FakeMember(FakeRole("Moderator"), FakeRole("Rust"), FakeRole("Student"))
    interaction = make_interaction(member, [])
    run_leave(interaction, what)
    assert [role.name for role in member.roles] == remaining
    assert "You have left" in reply(interaction)


def test_leave_without_a_role() -> None:
    member = FakeMember(FakeRole("Moderator"))
    interaction = make_interaction(member, [])
    run_leave(interaction, "Both")
    assert member.calls == []
    assert "nothing to leave" in reply(interaction)


def test_leave_reports_missing_permissions() -> None:
    member = FakeMember(FakeRole("Rust"))
    member.remove_roles = AsyncMock(side_effect=forbidden())
    interaction = make_interaction(member, [])
    run_leave(interaction, "Faction")
    assert "permission" in reply(interaction)


# --- Defections


@pytest.fixture
def channel(monkeypatch) -> MagicMock:  # noqa: ANN001
    monkeypatch.setattr(bot_config, "defection_channel_id", 7)
    monkeypatch.setattr(defection_announcer, "_last_announced", {})
    channel = MagicMock(spec=disnake.TextChannel)
    channel.send = AsyncMock()
    return channel


def switch(channel: MagicMock, *old: str, to: str = "Rust", member_id: int = 1) -> str:
    """Pick a faction and return the reply the member sees."""
    member = FakeMember(*(FakeRole(name) for name in old))
    member.id, member.mention = member_id, f"<@{member_id}>"
    member.guild = MagicMock()
    member.guild.get_channel = {7: channel}.get
    roles = [*member.roles, FakeRole("Rust")]
    interaction = make_interaction(member, roles)
    asyncio.run(Faction.faction.callback(Faction(MagicMock()), interaction, to))
    return reply(interaction)


@pytest.mark.parametrize("message", defection_announcer.MESSAGES)
def test_switching_is_announced_without_pinging(
    channel: MagicMock,
    monkeypatch,  # noqa: ANN001
    message: str,
) -> None:
    monkeypatch.setattr(defection_announcer, "MESSAGES", [message])
    switch(channel, "Java")
    channel.send.assert_awaited_once()
    text = channel.send.await_args.args[0]
    assert text.count("<@") == text.count("<@1>") == 1  # only tags the defector
    assert "**Java**" in text
    assert "**Rust**" in text
    assert "{" not in text
    mentions = channel.send.await_args.kwargs["allowed_mentions"].to_dict()
    assert mentions["parse"] == []
    assert not mentions.get("users")


def test_joining_or_repeating_a_faction_is_not_announced(channel: MagicMock) -> None:
    switch(channel)
    switch(channel, "Rust")
    channel.send.assert_not_awaited()


def test_cooldown_is_per_member(channel: MagicMock) -> None:
    switch(channel, "Java")
    switch(channel, "Python")
    assert channel.send.await_count == 1
    switch(channel, "Python", member_id=2)
    assert channel.send.await_count == 2


def test_cooldown_expires(channel: MagicMock, monkeypatch) -> None:  # noqa: ANN001
    switch(channel, "Java")
    monkeypatch.setattr(defection_announcer, "COOLDOWN", 0)
    switch(channel, "Python")
    assert channel.send.await_count == 2


def test_announcements_are_off_without_a_channel(
    channel: MagicMock,
    monkeypatch,  # noqa: ANN001
) -> None:
    monkeypatch.setattr(bot_config, "defection_channel_id", None)
    switch(channel, "Java")
    channel.send.assert_not_awaited()


def test_failed_announcement_does_not_affect_the_switch(channel: MagicMock) -> None:
    channel.send.side_effect = forbidden()
    assert "Welcome" in switch(channel, "Java")
