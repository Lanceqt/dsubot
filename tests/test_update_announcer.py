"""Tests for the update announcement. Nothing here contacts Discord."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import disnake
import pytest

from dsubot.utils.env_handler import BotConfig
from dsubot.utils.update_announcer import COMMIT_URL, announce_update

OLD, NEW = "a" * 40, "b" * 40
BOT_ID, OWNER_ID = 10, 20


def message(commit: str, author_id: int = BOT_ID) -> SimpleNamespace:
    return SimpleNamespace(
        author=SimpleNamespace(id=author_id), content=f"{COMMIT_URL}{commit}"
    )


def run(history: list, commit: str = NEW, channel_id: int | None = 5) -> AsyncMock:
    """Run the announcement and return the mocked send. History is newest first."""
    channel = MagicMock(spec=disnake.TextChannel)
    channel.history.return_value.__aiter__.return_value = history
    channel.send = AsyncMock()
    bot = MagicMock()
    bot.user.id = BOT_ID
    bot.get_guild.return_value = SimpleNamespace(
        owner_id=OWNER_ID, get_channel={5: channel}.get
    )
    config = BotConfig(mod_channel_id=channel_id, source_commit=commit)
    asyncio.run(announce_update(bot, config))
    return channel.send


@pytest.mark.parametrize(
    "history",
    [
        pytest.param([], id="first announcement"),
        pytest.param([message(OLD)], id="new version"),
        pytest.param([message(OLD), message(NEW)], id="rollback"),
        pytest.param([message(NEW, author_id=99)], id="posted by someone else"),
    ],
)
def test_update_pings_only_the_owner(history: list) -> None:
    send = run(history)
    send.assert_awaited_once()
    assert f"<@{OWNER_ID}>" in send.await_args.args[0]
    assert NEW in send.await_args.args[0]
    mentions = send.await_args.kwargs["allowed_mentions"].to_dict()
    assert mentions["parse"] == []  # no @everyone, roles or other users
    assert mentions["users"] == [OWNER_ID]


def test_restart_does_not_ping_again() -> None:
    run([message(NEW), message(OLD)]).assert_not_awaited()


@pytest.mark.parametrize(
    ("commit", "channel_id"), [("", 5), ("unknown", 5), (NEW, None), (NEW, 404)]
)
def test_missing_settings_do_not_crash(commit: str, channel_id: int | None) -> None:
    run([], commit, channel_id).assert_not_awaited()


def test_missing_permissions_do_not_crash() -> None:
    channel = MagicMock(spec=disnake.TextChannel)
    channel.history.side_effect = disnake.Forbidden(MagicMock(status=403), "no access")
    bot = MagicMock()
    bot.get_guild.return_value.get_channel.return_value = channel
    config = BotConfig(mod_channel_id=5, source_commit=NEW)
    asyncio.run(announce_update(bot, config))
    channel.send.assert_not_called()


def test_settings_are_read_from_the_environment(monkeypatch) -> None:  # noqa: ANN001
    monkeypatch.setenv("MOD_CHANNEL_ID", "123")
    monkeypatch.setenv("SOURCE_COMMIT", NEW)
    config = BotConfig()
    assert (config.mod_channel_id, config.source_commit) == (123, NEW)
    monkeypatch.setenv("MOD_CHANNEL_ID", "")
    assert BotConfig().mod_channel_id is None
