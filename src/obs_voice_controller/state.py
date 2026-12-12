"""Process commands into observable overlay state."""

import time
from dataclasses import asdict, dataclass
from typing import Any

from .commands import Command, parse
from .config import Config


@dataclass
class State:
    """Current overlay state and revision."""

    level: int = 0
    visible: bool = True
    done: bool = False
    revision: int = 0
    label: str = "Stars"


class Controller:
    """Apply commands and suppress repeats within a configurable window."""

    def __init__(self, config: Config):
        self.config = config
        self.state = State(label=config.counter_label)
        self.last: dict[Command, float] = {}

    def process(self, text: str, now: float | None = None) -> dict[str, Any]:
        """Return an event describing a recognized, ignored, or unknown input."""
        command = parse(text, self.config.commands)
        if command is None:
            return {"status": "unrecognized", "state": asdict(self.state)}
        now = time.monotonic() if now is None else now
        if (
            command in self.last
            and now - self.last[command] < self.config.cooldown_seconds
        ):
            return {"status": "cooldown", "state": asdict(self.state)}
        self.last[command] = now
        before = (self.state.level, self.state.visible, self.state.done)
        if command.action == "set" and command.level is not None:
            self.state.level = command.level
            self.state.done = False
        elif command.action == "increment":
            self.state.level = min(5, self.state.level + 1)
            self.state.done = False
        elif command.action == "decrement":
            self.state.level = max(0, self.state.level - 1)
            self.state.done = False
        elif command.action == "show":
            self.state.visible = True
        elif command.action == "hide":
            self.state.visible = False
        elif command.action == "complete":
            self.state.done = True
        changed = before != (self.state.level, self.state.visible, self.state.done)
        if changed:
            self.state.revision += 1
        return {
            "status": "applied" if changed else "unchanged",
            "action": command.action,
            "state": asdict(self.state),
        }
