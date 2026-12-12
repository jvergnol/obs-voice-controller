"""Offline microphone capture using sounddevice and Vosk."""

import json
import logging
import queue
import threading
from collections.abc import Callable
from pathlib import Path

log = logging.getLogger(__name__)


def list_devices() -> None:
    """Print available sounddevice inputs."""
    import sounddevice as sd

    for index, device in enumerate(sd.query_devices()):
        if device["max_input_channels"]:
            print(f"{index}: {device['name']}")


def listen(
    model_path: Path,
    device: int | None,
    on_text: Callable[[str], None],
    stop: threading.Event,
) -> None:
    """Capture final recognition results until stop is set; never upload audio."""
    import sounddevice as sd
    from vosk import KaldiRecognizer, Model, SetLogLevel

    if not model_path.is_dir():
        raise ValueError(f"Vosk model directory not found: {model_path}")
    SetLogLevel(-1)
    model = Model(str(model_path))
    if device is None:
        device = next(
            (
                i
                for i, item in enumerate(sd.query_devices())
                if "digital microphone" in item["name"].lower()
                and item["max_input_channels"]
            ),
            None,
        )
    rate = int(sd.query_devices(device, "input")["default_samplerate"])
    recognizer = KaldiRecognizer(model, rate)
    chunks: queue.Queue[bytes] = queue.Queue(maxsize=64)

    def callback(indata: bytes, frames: int, time_info: object, status: object) -> None:
        if status:
            log.warning('event=audio_status detail="%s"', status)
        try:
            chunks.put_nowait(bytes(indata))
        except queue.Full:
            log.warning("event=audio_queue_full")

    with sd.RawInputStream(
        device=device,
        samplerate=rate,
        blocksize=4000,
        dtype="int16",
        channels=1,
        callback=callback,
    ):
        while not stop.is_set():
            try:
                chunk = chunks.get(timeout=0.2)
            except queue.Empty:
                continue
            if recognizer.AcceptWaveform(chunk):
                text = json.loads(recognizer.Result()).get("text", "")
                if text:
                    on_text(str(text))
