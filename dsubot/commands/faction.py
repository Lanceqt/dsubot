"""module implements the faction command."""

from typing import Any

import disnake
from disnake.ext import commands

from dsubot import language_branding
from dsubot.utils.defection_announcer import announce_defection
from dsubot.utils.env_handler import bot_config
from dsubot.utils.role_management import swap_role

# Discord shows at most this many autocomplete suggestions at a time
MAX_SUGGESTIONS = 25


async def autocomplete_language(
    _interaction: disnake.ApplicationCommandInteraction[Any],
    user_input: str,
) -> list[str]:
    """Suggest languages matching what the user has typed so far."""
    query = user_input.strip().lower()
    matches = [
        lang for lang in language_branding.language_keys if query in lang.lower()
    ]
    # Names starting with the query come first, so "r" suggests R before JavaScript
    matches.sort(key=lambda lang: (not lang.lower().startswith(query), lang.lower()))
    return matches[:MAX_SUGGESTIONS]


class Faction(commands.Cog):
    """A cog for handling faction-related commands."""

    def __init__(self, bot: commands.InteractionBot) -> None:
        """Initialize the Faction cog."""
        self.bot = bot

    @commands.slash_command(
        name="faction",
        description="Pick your side! (this is very important)",
        guild_ids=[bot_config.guild_id],
    )
    async def faction(
        self,
        interaction: disnake.ApplicationCommandInteraction[Any],
        lang: str = commands.Param(
            description="Start typing the language you want to represent.",
            autocomplete=autocomplete_language,
        ),
    ) -> None:
        """Handle the faction command.

        which allows a user to select a lang to represent.
        """
        # Keeping the type checker happy in a best practice but unnecessary way
        if not interaction.guild:
            await interaction.response.send_message(
                "This command can only be used in a server!",
                ephemeral=True,
            )
            return

        member = interaction.guild.get_member(interaction.user.id)
        # Keeping the type checker happy in a best practice but unnecessary way
        if not member:
            await interaction.response.send_message(
                "Could not get member information.",
                ephemeral=True,
            )
            return

        # Autocomplete values are only suggestions, users can submit any text.
        # Without this check they could ask for any role on the server.
        if lang not in language_branding.language_keys:
            await interaction.response.send_message(
                f"I don't know the language '{lang}'. Pick one from the list!",
                ephemeral=True,
                allowed_mentions=disnake.AllowedMentions.none(),
            )
            return

        new_role = disnake.utils.get(interaction.guild.roles, name=lang)
        if not new_role:
            await interaction.response.send_message(
                f"Role for language {lang} not found.",
                ephemeral=True,
            )
            return

        try:
            old_faction = next(
                (
                    role.name
                    for role in member.roles
                    if role.name in language_branding.language_keys
                    and role.name != lang
                ),
                None,
            )
            changed = await swap_role(member, new_role, language_branding.language_keys)
            await interaction.response.send_message(
                f"Welcome to the {lang} faction! 🎉"
                if changed
                else f"You are already representing {lang}!",
                ephemeral=True,
            )
            if old_faction:
                await announce_defection(member, old_faction, lang)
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
    """Add the Faction cog to the bot."""
    bot.add_cog(Faction(bot))
