"""Run the local server or list available microphones."""

import argparse
import logging
from pathlib import Path

import uvicorn

from .app import create_app
from .config import load_config


def main() -> None:
    """Start the dashboard and optional offline microphone listener."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="YAML configuration file")
    parser.add_argument(
        "--model",
        type=Path,
        help="Local Vosk model directory (defaults to models/portfolio-model)",
    )
    parser.add_argument(
        "--simulate", action="store_true", help="Disable microphone capture"
    )
    parser.add_argument("--device", type=int, help="Input device index")
    parser.add_argument("--list-devices", action="store_true")
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    if args.list_devices:
        from .voice import list_devices

        list_devices()
        return
    try:
        config = load_config(args.config)
    except ValueError as exc:
        parser.error(str(exc))
    local_model = Path.cwd() / "models" / "portfolio-model"
    model = None if args.simulate else args.model
    if not args.simulate and model is None:
        if local_model.is_dir():
            model = local_model
        else:
            logging.getLogger(__name__).warning(
                "No model found at models/portfolio-model; starting in simulation mode"
            )
    uvicorn.run(
        create_app(config, model, args.device), host="127.0.0.1", port=args.port
    )
