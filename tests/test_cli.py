import sys
from unittest.mock import Mock

import pytest

from obs_voice_controller.cli import main


def test_cli_starts_loopback_server(monkeypatch):
    run = Mock()
    monkeypatch.setattr("obs_voice_controller.cli.uvicorn.run", run)
    monkeypatch.setattr(sys, "argv", ["obs-voice-controller", "--port", "9999"])
    main()
    assert run.call_args.kwargs["host"] == "127.0.0.1"
    assert run.call_args.kwargs["port"] == 9999


def test_cli_reports_missing_config(monkeypatch, tmp_path):
    monkeypatch.setattr(
        sys, "argv", ["obs-voice-controller", "--config", str(tmp_path / "missing")]
    )
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2


def test_cli_automatically_uses_local_model(monkeypatch, tmp_path):
    model = tmp_path / "models" / "portfolio-model"
    model.mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    create_app = Mock(return_value=object())
    monkeypatch.setattr("obs_voice_controller.cli.create_app", create_app)
    monkeypatch.setattr("obs_voice_controller.cli.uvicorn.run", Mock())
    monkeypatch.setattr(sys, "argv", ["obs-voice-controller"])
    main()
    assert create_app.call_args.args[1] == model


def test_simulation_overrides_local_model(monkeypatch, tmp_path):
    (tmp_path / "models" / "portfolio-model").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    create_app = Mock(return_value=object())
    monkeypatch.setattr("obs_voice_controller.cli.create_app", create_app)
    monkeypatch.setattr("obs_voice_controller.cli.uvicorn.run", Mock())
    monkeypatch.setattr(sys, "argv", ["obs-voice-controller", "--simulate"])
    main()
    assert create_app.call_args.args[1] is None


def test_default_port_is_separate_from_original(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    run = Mock()
    monkeypatch.setattr("obs_voice_controller.cli.uvicorn.run", run)
    monkeypatch.setattr(sys, "argv", ["obs-voice-controller", "--simulate"])
    main()
    assert run.call_args.kwargs["port"] == 8766
