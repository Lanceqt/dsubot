"""Publicly announces members who switch from one faction to another."""

import logging
import time

import disnake

from dsubot.utils.env_handler import bot_config

logger = logging.getLogger(__name__)

# Seconds before the same member can be announced again, to prevent spam
COOLDOWN = 10 * 60
_last_announced: dict[int, float] = {}


async def announce_defection(member: disnake.Member, old: str, new: str) -> None:
    """Announce that a member switched faction, if a channel is configured."""
    channel_id = bot_config.defection_channel_id
    if channel_id is None:
        return

    now = time.monotonic()
    last = _last_announced.get(member.id)
    if last is not None and now - last < COOLDOWN:
        return

    channel = member.guild.get_channel(channel_id)
    if not isinstance(channel, disnake.TextChannel):
        logger.error("Defection channel %s not found.", channel_id)
        return

    # Set before sending, so two quick switches can't both get through
    _last_announced[member.id] = now
    try:
        await channel.send(
            f"🚨 {member.mention} has abandoned **{old}** for **{new}**!",
            # Shows the member's name without sending them a notification
            allowed_mentions=disnake.AllowedMentions.none(),
        )
    except disnake.HTTPException:
        logger.exception("Could not announce the defection")
