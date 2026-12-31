"""Module containing language and color data."""

from collections.abc import KeysView
from dataclasses import dataclass


@dataclass(frozen=True)
class ColorInfo:
    """Represents a role color, defined by its hex code."""

    hex_code: str

    @property
    def int_value(self) -> int:
        """Return the integer Discord expects, calculated from the hex code.

        Calculating it means the two values can never disagree.
        """
        return int(self.hex_code.removeprefix("#"), 16)


# Based on each language's logo or its color on GitHub. Colors that were too dark for
# Discord's dark themes are lightened, keeping the hue. tests/test_bot.py checks this.
language_branding: dict[str, ColorInfo] = {
    "Python": ColorInfo(hex_code="#4887BD"),  # Python Blue
    "JavaScript": ColorInfo(hex_code="#F7DF1E"),  # JS Yellow
    "Java": ColorInfo(hex_code="#B3751E"),  # Java Brown
    "C#": ColorInfo(hex_code="#2A9627"),  # C# Green
    "C++": ColorInfo(hex_code="#3C86CC"),  # C++ Blue
    "C": ColorInfo(hex_code="#A8B9CC"),  # C Light Blue
    "PHP": ColorInfo(hex_code="#7A7EB7"),  # PHP Purple
    "Go": ColorInfo(hex_code="#00ADD8"),  # Go Cyan
    "Swift": ColorInfo(hex_code="#F05138"),  # Swift Orange-Red
    "Kotlin": ColorInfo(hex_code="#A97BFF"),  # Kotlin Purple
    "Ruby": ColorInfo(hex_code="#E54D43"),  # Ruby Red
    "Dart": ColorInfo(hex_code="#40C4FF"),  # Dart Blue
    "R": ColorInfo(hex_code="#198CE7"),  # R Blue
    "Objective-C": ColorInfo(hex_code="#F09433"),  # ObjC Orange
    "TypeScript": ColorInfo(hex_code="#3E85D4"),  # TS Blue
    "Scala": ColorInfo(hex_code="#ED443E"),  # Scala Red
    "Perl": ColorInfo(hex_code="#0298C3"),  # Perl Blue
    "Lua": ColorInfo(hex_code="#737CC9"),  # Lua Blue
    "Haskell": ColorInfo(hex_code="#887AB3"),  # Haskell Purple
    # Rust's brand black is unusable: Discord treats #000000 as "no color"
    "Rust": ColorInfo(hex_code="#DEA584"),  # Rust Tan
    "Delphi": ColorInfo(hex_code="#F5373E"),  # Delphi Red
    "OCaml": ColorInfo(hex_code="#EC6813"),  # OCaml Orange
    "F#": ColorInfo(hex_code="#BB48FF"),  # F# Purple
    "Elixir": ColorInfo(hex_code="#A565D9"),  # Elixir Purple
    "Gleam": ColorInfo(hex_code="#FFAFF3"),  # Gleam Pink
    "Zig": ColorInfo(hex_code="#F7A41D"),  # Zig Orange
    "Nix": ColorInfo(hex_code="#7EBAE4"),  # Nix Blue
    "SQL": ColorInfo(hex_code="#E38C00"),  # SQL Orange
    "Bash": ColorInfo(hex_code="#4EAA25"),  # Bash Green
    "PowerShell": ColorInfo(hex_code="#5391FE"),  # PowerShell Blue
}

language_keys: KeysView[str] = language_branding.keys()
