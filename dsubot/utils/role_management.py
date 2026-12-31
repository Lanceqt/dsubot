"""Provides utility functions for managing roles in a Discord guild.

Functions:
    ensure_language_roles(bot: commands.InteractionBot, guild_id: int) -> None:
        Ensures that all language roles from language_branding exist in the guild.
    ensure_title_roles(bot: commands.InteractionBot, guild_id: int) -> None:
        Ensures that all title roles from title_branding exist in the guild.
    swap_role(member, new_role, group) -> bool:
        Gives a member a role and removes their other roles from the same group.
"""

import logging
from collections.abc import Collection

import disnake
from disnake.ext import commands

from dsubot import language_branding, title_branding

logger = logging.getLogger(__name__)


async def swap_role(
    member: disnake.Member,
    new_role: disnake.Role,
    group: Collection[str],
) -> bool:
    """Give a member a role and remove their other roles from the same group.

    The new role is added first, so a failure never leaves the member without one.
    Returns False if the member already had exactly this role.
    """
    old_roles = [
        role for role in member.roles if role.name in group and role != new_role
    ]
    already_has_role = new_role in member.roles
    if already_has_role and not old_roles:
        return False

    if not already_has_role:
        await member.add_roles(new_role)
    if old_roles:
        await member.remove_roles(*old_roles)
    return True


async def ensure_language_roles(bot: commands.InteractionBot, guild_id: int) -> None:
    """Ensure that all language roles from language_branding exist in the guild.

    Creates any missing roles and corrects the color of existing ones.
    """
    guild = bot.get_guild(guild_id)
    if not guild:
        logger.error("Guild with ID %s not found.", guild_id)
        return

    all_roles = await guild.fetch_roles()
    existing_roles = {role.name: role for role in all_roles}
    for language, color_info in language_branding.language_branding.items():
        color = disnake.Color(color_info.int_value)
        existing_role = existing_roles.get(language)
        if existing_role:
            if existing_role.color == color:
                logger.info("Role already exists: %s", language)
                continue

            logger.info("Updating color of language role: %s", language)
            try:
                await existing_role.edit(color=color, reason="Correcting role color")
            except disnake.HTTPException:
                logger.exception("Could not update color of role: %s", language)
            continue

        logger.info("Creating language role: %s", language)
        try:
            await guild.create_role(
                name=language,
                color=color,
                reason="Creating language role",
            )
        except disnake.errors.Forbidden:
            logger.exception("Missing permissions to create role: %s", language)


async def ensure_title_roles(bot: commands.InteractionBot, guild_id: int) -> None:
    """Ensure that all title roles from title_branding exist in the guild.

    Creates any missing roles.
    """
    guild = bot.get_guild(guild_id)
    if not guild:
        logger.error("Guild with ID %s not found.", guild_id)
        return

    all_roles = await guild.fetch_roles()
    existing_roles = {role.name: role for role in all_roles}
    for title in title_branding.title_branding:  # Iterate directly over keys
        if title in existing_roles:
            logger.info("Title role already exists: %s", title)
            continue

        logger.info("Creating title role: %s", title)
        try:
            await guild.create_role(
                name=title,
                mentionable=False,
                reason="Creating title role",
            )
        except disnake.errors.Forbidden:
            logger.exception("Missing permissions to create title role: %s", title)
