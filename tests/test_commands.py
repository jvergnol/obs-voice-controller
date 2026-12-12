import pytest

from obs_voice_controller.commands import Command, parse


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("please level one now", Command("set", 1)),
        ("pon nivel máximo ahora", Command("set", 5)),
        ("quitar estrella", Command("decrement")),
        ("superlevel one", None),
        ("activate starfish", None),
    ],
)
def test_parse(text, expected):
    assert parse(text) == expected
