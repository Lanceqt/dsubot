"""Tells the server owner when a new version of the bot has been deployed."""

import logging
import re

import disnake
from disnake.ext import commands

from dsubot.utils.env_handler import BotConfig

logger = logging.getLogger(__name__)

COMMIT_URL = "https://github.com/Lanceqt/dsubot/commit/"
# How many recent messages to search for the previous announcement
HISTORY_LIMIT = 500


async def announce_update(bot: commands.InteractionBot, config: BotConfig) -> None:
    """Ping the server owner in the moderator channel if this is a new version.

    The bot also starts after crashes and restarts, so the running commit is compared
    with the last announced one. That is read from the channel itself, because files
    written by the bot are lost when Coolify replaces its container.
    """
    commit = config.source_commit
    # Coolify sets this to a commit hash, or to "unknown" if it doesn't have one
    if config.mod_channel_id is None or not re.fullmatch(r"[0-9a-f]{40}", commit):
        logger.info("Update announcements are off: no moderator channel or commit set")
        return

    guild = bot.get_guild(config.guild_id)
    channel = guild.get_channel(config.mod_channel_id) if guild else None
    if not guild or not isinstance(channel, disnake.TextChannel):
        logger.error("Moderator channel %s not found.", config.mod_channel_id)
        return

    try:
        # Messages come newest first, so the first match is the latest announcement
        async for message in channel.history(limit=HISTORY_LIMIT):
            if message.author.id == bot.user.id and COMMIT_URL in message.content:
                if commit in message.content:
                    logger.info("Update already announced: %s", commit)
                    return
                break

        await channel.send(
            f"<@{guild.owner_id}> I've been updated and I'm back online! 🚀 "
            f"Version: [{commit[:7]}](<{COMMIT_URL}{commit}>)",
            allowed_mentions=disnake.AllowedMentions(
                everyone=False,
                roles=False,
                users=[disnake.Object(guild.owner_id)],
            ),
        )
    except disnake.HTTPException:
        logger.exception("Could not announce the update in the moderator channel")
