from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from obs_voice_controller.app import allowed_origin, create_app
from obs_voice_controller.config import load_config
from obs_voice_controller.state import Controller


def test_original_commands_and_cooldown():
    controller = Controller(load_config())
    assert controller.process("nivel 3", now=10)["state"]["level"] == 3
    assert controller.process("activando estrella", now=11)["state"]["level"] == 4
    assert controller.process("activar estrella", now=11.5)["status"] == "cooldown"
    assert controller.process("misión completada", now=12)["state"]["done"] is True
    assert controller.process("reiniciar estrellas", now=13)["state"]["done"] is False
    assert controller.state.level == 0


def test_limits_and_visibility():
    controller = Controller(load_config())
    assert controller.process("quitar estrella", now=0)["status"] == "unchanged"
    assert controller.process("nivel máximo", now=1)["state"]["level"] == 5
    assert controller.process("activate star", now=2)["status"] == "unchanged"
    assert controller.process("hide overlay", now=3)["state"]["visible"] is False
    assert controller.process("show overlay", now=4)["state"]["visible"] is True
    assert controller.process("nonsense", now=5)["status"] == "unrecognized"


def test_config_rejects_invalid(tmp_path: Path):
    config = tmp_path / "commands.yml"
    config.write_text("commands: {hello: {action: set, level: 8}}")
    with pytest.raises(ValueError, match="level"):
        load_config(config)
    config.write_text("commands: {}")
    with pytest.raises(ValueError, match="at least one"):
        load_config(config)


def test_websocket_and_simulation():
    with TestClient(create_app()) as client:
        assert client.get("/").status_code == 200
        assert client.get("/overlay").status_code == 200
        assert client.get("/api/state").json()["voice"] == "disabled"
        with client.websocket_connect("/ws") as socket:
            assert socket.receive_json()["status"] == "connected"
            response = client.post("/api/command", json={"text": "nivel uno"})
            assert response.json()["state"]["level"] == 1
            assert socket.receive_json()["state"]["level"] == 1
        assert client.post("/api/command", json={"text": ""}).status_code == 422
        assert (
            client.post(
                "/api/command",
                json={"text": "level one"},
                headers={"Origin": "https://evil.test"},
            ).status_code
            == 403
        )


def test_origins():
    assert allowed_origin("http://localhost:8765")
    assert allowed_origin("null")
    assert not allowed_origin("https://localhost.evil.test")
