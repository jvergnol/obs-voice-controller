"""Recognize complete configured command phrases in a transcript."""

import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Command:
    """A state operation and optional level."""

    action: str
    level: int | None = None


def normalize(text: str) -> str:
    """Case-fold and remove accents for speech transcripts."""
    # Adapted from the original prototype's NFD accent normalization.
    return "".join(
        c
        for c in unicodedata.normalize("NFD", text.casefold())
        if not unicodedata.combining(c)
    ).strip()


def parse(text: str, phrases: Mapping[str, Command] | None = None) -> Command | None:
    """Find the first complete phrase, preferring the longest on a tie."""
    if phrases is None:
        from .config import load_config

        phrases = load_config().commands
    text = normalize(text)
    matches = []
    for phrase, command in phrases.items():
        phrase = normalize(phrase)
        match = re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text)
        if match:
            matches.append((match.start(), -len(phrase), command))
    return min(matches, key=lambda item: (item[0], item[1]))[2] if matches else None
