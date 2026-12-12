# OBS Voice Controller

![Abstract microphone and five stars](docs/assets/banner.webp)

*Original AI-generated illustration; not a screenshot of the application.*

[![CI](https://github.com/jvergnol/obs-voice-controller/actions/workflows/ci.yml/badge.svg)](https://github.com/jvergnol/obs-voice-controller/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green)

A local voice-driven overlay controller for streaming. Speech stays on your machine; a browser source receives state changes over WebSockets. The dashboard can simulate phrases without a microphone, Vosk model, or OBS. The CI badge will only resolve after publication and a successful Actions run.

## Problem

A streamer needs a quick, repeatable way to update a simple overlay without reaching for controls. This project separates speech capture from the event and presentation layers so both the control logic and demo can be tested without streaming hardware.

## Features

- Five levels, customizable counter label, visibility and a mission-complete alert.
- Complete-phrase English and Spanish commands, accent normalization and configurable cooldown.
- Local WebSocket updates, reconnecting browser clients and a diagnostics/simulation page.
- Optional offline Vosk microphone capture and input-device selection.
- YAML configuration and independent controller state.

## Architecture

```mermaid
flowchart LR
    M[Microphone] --> V[Vosk recognition]
    D[Dashboard simulator] --> P[Command parser]
    V --> P
    C[YAML configuration] --> P
    P --> S[Event processor and state]
    S --> W[WebSocket]
    W --> O[Browser overlay / OBS]
```

## Installation

Requires uv and Python 3.10 or newer. FFmpeg is not needed for this project. For voice capture, install PortAudio using your operating system's package manager if it is not already available, and obtain a compatible Vosk model separately. Check that model's license before using or redistributing it.

```bash
uv sync --locked --extra voice
```

For simulation only, run `uv sync --locked` and use `uv run --locked obs-voice-controller --simulate`. Include `--extra voice` in `uv sync` and `uv run` commands when using the microphone. To enable voice by default, place a compatible Vosk model at `models/portfolio-model` (the model is not included in this repository):

```bash
mkdir -p models
cp -a /path/to/your/vosk-model models/portfolio-model
```

## Quick start and demo

```bash
# From the repository root, start without accessing the microphone:
uv run --locked --extra voice obs-voice-controller --simulate
# Omit --simulate to enable the local model when available.
```

With a model at `models/portfolio-model`, the microphone starts automatically. A device whose name contains `Digital Microphone` is preferred; otherwise the system default is used. Without a model, the app logs a warning and starts in simulation mode. Use `uv run --locked --extra voice obs-voice-controller --simulate` to explicitly disable microphone capture.

Open <http://127.0.0.1:8766/>. Enter `nivel máximo`, `activate star`, or `misión completada`. Open <http://127.0.0.1:8766/overlay> in a second tab to see live changes. That same URL can be used as an OBS Browser Source; the page has a transparent background.

```bash
# List microphones, then run offline speech recognition
uv run --locked --extra voice obs-voice-controller --list-devices
uv run --locked --extra voice obs-voice-controller --model /path/to/vosk-model --device 1
# Optional local settings and port
uv run --locked --extra voice obs-voice-controller --config commands.yaml --port 8766
```

No model or third-party artwork is included. Provenance of the original prototype is recorded in `PROVENANCE.md`; the maintained application adapts its microphone capture and command/state behavior, while the overlay artwork is newly drawn in CSS and text.

## Configuration

Copy `src/obs_voice_controller/defaults.yaml` to `commands.yaml` and modify it. The config replaces, rather than merges with, defaults. Set commands accept levels 0–5. Other actions are `increment`, `decrement`, `show`, `hide`, and `complete`. Repeat suppression is per action and level, not per text spelling.

```yaml
cooldown_seconds: 1.0
counter_label: Stars
commands:
  level one: {action: set, level: 1}
  activar estrella: {action: increment}
  misión completada: {action: complete}
```

Restart the application after changing settings. The dashboard reports voice status and accepts simulated commands; settings are edited through YAML, not through the dashboard.

## API and sample output

```bash
curl -s -X POST http://127.0.0.1:8766/api/command \
  -H 'Content-Type: application/json' -d '{"text":"nivel dos"}'
```

```json
{"status":"applied","action":"set","state":{"level":2,"visible":true,"done":false,"revision":1,"label":"Stars"}}
```

`GET /api/state` reports the current state and voice status. `/ws` sends an initial state and subsequent events; clients must reconnect after disconnection. State is in memory and resets on restart.

## Testing

```bash
make lint typecheck test
```

Tests cover parsing, command handling, HTTP and WebSocket simulation. A real microphone and model are required to exercise capture end to end.

## Performance and limitations

Recognition runs in a background thread with a bounded audio queue; audio can be dropped if recognition cannot keep up. CPU and latency vary with model, device and hardware. Only final Vosk transcripts are acted upon. Commands can be misrecognized, and cooldown does not eliminate all false activations. There is no semantic intent model, persistent state, in-browser config editor, user authentication, or production network deployment. Verify microphone operation on the target machine.

## Security

The server binds to `127.0.0.1` only. It is designed for a trusted local machine, not exposure to the internet or a shared host. Browser requests from non-local origins are rejected; opaque `null` origins are accepted for WebSocket overlay viewing but rejected for command POST requests. Local processes can send commands. Do not place secrets in configuration or enable network forwarding. Speech and transcripts are not uploaded; logs record command status and action, not full transcripts.

## Roadmap

- Optional token-based access and stronger local origin policy.
- Editable settings with validation in the dashboard.
- Device/model diagnostics and hardware-backed integration tests.

## License

MIT for the portfolio code. See `PROVENANCE.md` for provenance and the separate model license for any model you download.
