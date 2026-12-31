"""Module for handling title role assignment for software developers."""

from typing import Any

import disnake
from disnake.ext import commands

from dsubot import title_branding
from dsubot.utils.env_handler import bot_config
from dsubot.utils.role_management import swap_role


class Title(commands.Cog):
    """A cog for handling the title command."""

    def __init__(self, bot: commands.InteractionBot) -> None:
        """Initialize the Title cog."""
        self.bot = bot

    @commands.slash_command(
        name="title",
        description="What is your job title? (example, full-stack developer)",
        guild_ids=[bot_config.guild_id],
    )
    async def title(
        self,
        interaction: disnake.ApplicationCommandInteraction[Any],
        title_choice: str = commands.Param(
            description="The job title you want to set.",
            choices=[
                disnake.OptionChoice(name=title, value=title)
                for title in title_branding.title_branding
            ],
        ),
    ) -> None:
        """Assign a job title to the user by updating their roles."""
        if not interaction.guild:
            await interaction.response.send_message(
                "This command can only be used in a server!",
                ephemeral=True,
            )
            return

        member = interaction.guild.get_member(interaction.user.id)
        if not member:
            await interaction.response.send_message(
                "Could not retrieve member information.",
                ephemeral=True,
            )
            return

        # Get the role from the guild that matches the chosen title
        new_role = disnake.utils.get(interaction.guild.roles, name=title_choice)
        if not new_role:
            await interaction.response.send_message(
                f"Role for title {title_choice} not found.",
                ephemeral=True,
            )
            return

        try:
            changed = await swap_role(member, new_role, title_branding.title_keys)
            await interaction.response.send_message(
                f"Your title has been set to {title_choice}."
                if changed
                else f"You already have the title {title_choice}!",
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
    """Add the Title cog to the bot."""
    bot.add_cog(Title(bot))
