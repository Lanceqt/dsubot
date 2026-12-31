"""Module containing title branding data for software developer titles."""

from collections.abc import KeysView
from dataclasses import dataclass


@dataclass(frozen=True)
class TitleInfo:
    """Represents basic information for a developer title."""

    display_name: str


# Discord allows at most 25 fixed choices, so /title needs autocomplete beyond that
title_branding: dict[str, TitleInfo] = {
    "Fullstack Developer": TitleInfo(display_name="Fullstack Developer"),
    "Backend Developer": TitleInfo(display_name="Backend Developer"),
    "Frontend Developer": TitleInfo(display_name="Frontend Developer"),
    "Software Engineer": TitleInfo(display_name="Software Engineer"),
    "DevOps Engineer": TitleInfo(display_name="DevOps Engineer"),
    "Data Scientist": TitleInfo(display_name="Data Scientist"),
    "Mobile Developer": TitleInfo(display_name="Mobile Developer"),
    "QA Engineer": TitleInfo(display_name="QA Engineer"),
    "Cloud Engineer": TitleInfo(display_name="Cloud Engineer"),
    "Security Engineer": TitleInfo(display_name="Security Engineer"),
    "OS Developer": TitleInfo(display_name="OS Developer"),
    "Student": TitleInfo(display_name="Student"),
    "Data Engineer": TitleInfo(display_name="Data Engineer"),
    "AI/ML Engineer": TitleInfo(display_name="AI/ML Engineer"),
    "Embedded Developer": TitleInfo(display_name="Embedded Developer"),
    "Game Developer": TitleInfo(display_name="Game Developer"),
    # Just for fun
    "AI Agent Manager": TitleInfo(display_name="AI Agent Manager"),
    "AI Prompter Extraordinaire": TitleInfo(display_name="AI Prompter Extraordinaire"),
    "Vibe Coder": TitleInfo(display_name="Vibe Coder"),
    "YAML Engineer": TitleInfo(display_name="YAML Engineer"),
    "Professional Googler": TitleInfo(display_name="Professional Googler"),
    "Rubber Duck Consultant": TitleInfo(display_name="Rubber Duck Consultant"),
}

title_keys: KeysView[str] = title_branding.keys()
