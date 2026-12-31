Bot for the [danish software developer Discord](https://discord.gg/U8tM9GpsE6).

## Tests

Run `uv run pytest`. GitHub also runs the tests on every pull request.

## Settings

Set these as environment variables, or in a `.env` file:

| Name | Required | Description |
|---|---|---|
| `TOKEN` | Yes | The bot's Discord token |
| `GUILD_ID` | Yes | The ID of the Discord server |
| `MOD_CHANNEL_ID` | No | Channel where the bot pings the server owner after an update. The bot needs View Channel, Send Messages and Read Message History there. |
| `DEFECTION_CHANNEL_ID` | No | Channel where faction switches are announced. The bot needs View Channel and Send Messages there. |

Update announcements also need `SOURCE_COMMIT`, which Coolify sets automatically.
