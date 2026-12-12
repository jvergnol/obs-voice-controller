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
