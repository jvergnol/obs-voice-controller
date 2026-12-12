"""Load and validate local YAML configuration."""

from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Any

import yaml

from .commands import Command, normalize


@dataclass(frozen=True)
class Config:
    """User-facing command map and controller settings."""

    commands: dict[str, Command]
    cooldown_seconds: float
    counter_label: str


def load_config(path: Path | None = None) -> Config:
    """Read a config file, raising ValueError for malformed settings."""
    try:
        text = (
            path.read_text(encoding="utf-8")
            if path
            else files(__package__)
            .joinpath("defaults.yaml")
            .read_text(encoding="utf-8")
        )
        data: Any = yaml.safe_load(text)
        if not isinstance(data, dict) or not isinstance(data.get("commands"), dict):
            raise ValueError("invalid configuration: commands must be a mapping")  # noqa: TRY004
        cooldown = float(data.get("cooldown_seconds", 1))
        if not 0 <= cooldown <= 60:
            raise ValueError("cooldown_seconds must be between 0 and 60")
        label = data.get("counter_label", "Stars")
        if not isinstance(label, str) or not 1 <= len(label) <= 40:
            raise ValueError("counter_label must have 1 to 40 characters")
        commands: dict[str, Command] = {}
        for phrase, spec in data["commands"].items():
            if (
                not isinstance(phrase, str)
                or not phrase.strip()
                or not isinstance(spec, dict)
            ):
                raise ValueError("invalid command entry")
            action = spec.get("action")
            level = spec.get("level")
            if action not in {
                "set",
                "increment",
                "decrement",
                "show",
                "hide",
                "complete",
            }:
                raise ValueError("invalid action")
            if action == "set" and (type(level) is not int or not 0 <= level <= 5):
                raise ValueError("set commands require a level from 0 to 5")
            if action != "set" and level is not None:
                raise ValueError("level is only valid for set commands")
            key = normalize(phrase.strip())
            if key in commands:
                raise ValueError("duplicate normalized command phrase")
            commands[key] = Command(action, level)
        if not commands:
            raise ValueError("at least one command is required")
        return Config(commands, cooldown, label)
    except (OSError, yaml.YAMLError, TypeError) as exc:
        raise ValueError(f"Unable to load configuration: {exc}") from exc
