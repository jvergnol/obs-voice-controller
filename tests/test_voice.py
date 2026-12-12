import json
import sys
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from obs_voice_controller.voice import list_devices, listen


def test_capture_dispatches_final_results(monkeypatch, tmp_path: Path):
    stop = threading.Event()
    received = []

    class Stream:
        def __init__(self, **kwargs):
            self.callback = kwargs["callback"]

        def __enter__(self):
            self.callback(b"audio", 5, None, None)
            return self

        def __exit__(self, *args):
            return False

    recognizer = SimpleNamespace(
        AcceptWaveform=lambda data: data == b"audio",
        Result=lambda: json.dumps({"text": "nivel uno"}),
    )
    sd = SimpleNamespace(
        query_devices=lambda *args: {"default_samplerate": 16000}, RawInputStream=Stream
    )
    vosk = SimpleNamespace(
        Model=lambda path: object(),
        KaldiRecognizer=lambda model, rate: recognizer,
        SetLogLevel=lambda n: None,
    )
    monkeypatch.setitem(sys.modules, "sounddevice", sd)
    monkeypatch.setitem(sys.modules, "vosk", vosk)

    def on_text(text):
        received.append(text)
        stop.set()

    listen(tmp_path, 1, on_text, stop)
    assert received == ["nivel uno"]


def test_missing_model_and_device_listing(monkeypatch, tmp_path: Path, capsys):
    sd = SimpleNamespace(
        query_devices=lambda *args: [
            {"name": "Mic", "max_input_channels": 1},
            {"name": "Speaker", "max_input_channels": 0},
        ]
    )
    vosk = SimpleNamespace(Model=Mock(), KaldiRecognizer=Mock(), SetLogLevel=Mock())
    monkeypatch.setitem(sys.modules, "sounddevice", sd)
    monkeypatch.setitem(sys.modules, "vosk", vosk)
    list_devices()
    assert "Mic" in capsys.readouterr().out
    with pytest.raises(ValueError, match="not found"):
        listen(tmp_path / "missing", None, lambda text: None, threading.Event())


def test_auto_selects_digital_microphone(monkeypatch, tmp_path):
    stop = threading.Event()
    selected = []

    def query(*args):
        if not args:
            return [
                {"name": "Other", "max_input_channels": 1},
                {"name": "Digital Microphone", "max_input_channels": 1},
            ]
        selected.append(args[0])
        return {"default_samplerate": 16000}

    class Stream:
        def __init__(self, **kwargs):
            selected.append(kwargs["device"])

        def __enter__(self):
            stop.set()
            return self

        def __exit__(self, *args):
            return False

    monkeypatch.setitem(
        sys.modules,
        "sounddevice",
        SimpleNamespace(query_devices=query, RawInputStream=Stream),
    )
    monkeypatch.setitem(
        sys.modules,
        "vosk",
        SimpleNamespace(Model=Mock(), KaldiRecognizer=Mock(), SetLogLevel=Mock()),
    )
    listen(tmp_path, None, lambda text: None, stop)
    assert selected == [1, 1]
