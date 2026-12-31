"""Set fake settings before dsubot is imported, so tests never use a real token."""

import os

os.environ["TOKEN"] = "fake-token-for-tests"
os.environ["GUILD_ID"] = "1"
