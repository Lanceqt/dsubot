"""Module for the leave command, which removes a member's faction or title."""

from typing import Any

import disnake
from disnake.ext import commands

from dsubot import language_branding, title_branding
from dsubot.utils.env_handler import bot_config

LEAVE_CHOICES = {
    "Faction": language_branding.language_keys,
    "Title": title_branding.title_keys,
    "Both": language_branding.language_keys | title_branding.title_keys,
}


class Leave(commands.Cog):
    """A cog for handling the leave command."""

    def __init__(self, bot: commands.InteractionBot) -> None:
        """Initialize the Leave cog."""
        self.bot = bot

    @commands.slash_command(
        name="leave",
        description="Leave your faction, drop your title, or both.",
        guild_ids=[bot_config.guild_id],
    )
    async def leave(
        self,
        interaction: disnake.ApplicationCommandInteraction[Any],
        what: str = commands.Param(
            description="What do you want to leave?",
            choices=list(LEAVE_CHOICES),
        ),
    ) -> None:
        """Remove the member's faction and/or title roles."""
        member = (
            interaction.guild.get_member(interaction.user.id)
            if interaction.guild
            else None
        )
        if not member:
            await interaction.response.send_message(
                "Could not get member information.",
                ephemeral=True,
            )
            return

        roles = [role for role in member.roles if role.name in LEAVE_CHOICES[what]]
        if not roles:
            await interaction.response.send_message(
                "You have nothing to leave!",
                ephemeral=True,
            )
            return

        try:
            await member.remove_roles(*roles)
            names = ", ".join(role.name for role in roles)
            await interaction.response.send_message(
                f"You have left: {names} 👋",
                ephemeral=True,
            )
        except disnake.Forbidden:
            await interaction.response.send_message(
                "I don't have permission to manage roles!",
                ephemeral=True,
            )
        except disnake.HTTPException as e:
            await interaction.response.send_message(
                f"Failed to manage roles: {e!s}",
                ephemeral=True,
            )


def setup(bot: commands.InteractionBot) -> None:
    """Add the Leave cog to the bot."""
    bot.add_cog(Leave(bot))
