"""Publicly announces members who switch from one faction to another."""

import logging
import random
import time

import disnake

from dsubot.utils.env_handler import bot_config

logger = logging.getLogger(__name__)

# Seconds before the same member can be announced again, to prevent spam
COOLDOWN = 10 * 60
_last_announced: dict[int, float] = {}

# One of these is picked at random for each announcement
MESSAGES = [
    "🚨 {member} has abandoned **{old}** for **{new}**!",
    "🏳️ {member} has surrendered to **{new}**. **{old}** will remember this.",
    "💔 **{old}** just got dumped. {member} is with **{new}** now.",
    "🕵️ {member} was a **{new}** agent all along. **{old}** never suspected a thing.",
    "📦 {member} packed their bags and left **{old}** for **{new}**.",
]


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
            random.choice(MESSAGES).format(member=member.mention, old=old, new=new),
            # The member's name shows as a tag, but nobody gets a notification
            allowed_mentions=disnake.AllowedMentions.none(),
        )
    except disnake.HTTPException:
        logger.exception("Could not announce the defection")
