"""Local HTTP and WebSocket interface for the overlay."""

import asyncio
import logging
import threading
from contextlib import asynccontextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .config import Config, load_config
from .state import Controller

log = logging.getLogger(__name__)
WEB = Path(__file__).parent / "web"


class Input(BaseModel):
    """Text entered through the diagnostic simulator."""

    text: str = Field(min_length=1, max_length=500)


def allowed_origin(origin: str | None) -> bool:
    """Restrict browser access to local origins and OBS's opaque origin."""
    if not origin or origin == "null":
        return True
    try:
        parts = urlsplit(origin)
        return parts.scheme in {"http", "https"} and parts.hostname in {
            "localhost",
            "127.0.0.1",
            "::1",
        }
    except ValueError:
        return False


def create_app(
    config: Config | None = None, model: Path | None = None, device: int | None = None
) -> FastAPI:
    """Construct an isolated app instance for a local session."""
    controller = Controller(config or load_config())
    sockets: set[WebSocket] = set()
    stop = threading.Event()
    health: dict[str, str] = {"voice": "disabled" if model is None else "starting"}

    async def dispatch(text: str) -> dict[str, Any]:
        event = controller.process(text)
        log.info(
            "event=command status=%s action=%s",
            event["status"],
            event.get("action", "none"),
        )
        for socket in tuple(sockets):
            try:
                await socket.send_json(event)
            except (RuntimeError, WebSocketDisconnect):
                sockets.discard(socket)
        return event

    @asynccontextmanager
    async def lifespan(app: FastAPI):  # type: ignore[no-untyped-def]
        thread = None
        if model is not None:
            from .voice import listen

            loop = asyncio.get_running_loop()

            def run_voice() -> None:
                try:
                    health["voice"] = "initializing or listening"

                    def on_text(text: str) -> None:
                        asyncio.run_coroutine_threadsafe(dispatch(text), loop)

                    listen(model, device, on_text, stop)
                except Exception:
                    health["voice"] = "error; inspect server logs"
                    log.exception("event=voice_failure")

            thread = threading.Thread(target=run_voice, daemon=True)
            thread.start()
        yield
        stop.set()
        if thread is not None:
            await asyncio.to_thread(thread.join, 2)

    app = FastAPI(title="OBS Voice Controller", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=WEB), name="static")

    @app.get("/")
    async def dashboard() -> FileResponse:
        return FileResponse(WEB / "index.html")

    @app.get("/overlay")
    async def overlay() -> FileResponse:
        return FileResponse(WEB / "overlay.html")

    @app.get("/api/state")
    async def state() -> dict[str, Any]:
        return {"state": asdict(controller.state), "voice": health["voice"]}

    @app.post("/api/command")
    async def command(item: Input, request: Request) -> dict[str, Any]:
        if request.headers.get("origin") == "null" or not allowed_origin(
            request.headers.get("origin")
        ):
            raise HTTPException(status_code=403, detail="Origin not allowed")
        return await dispatch(item.text)

    @app.websocket("/ws")
    async def websocket(socket: WebSocket) -> None:
        if not allowed_origin(socket.headers.get("origin")):
            await socket.close(code=1008)
            return
        await socket.accept()
        sockets.add(socket)
        try:
            await socket.send_json(
                {"status": "connected", "state": asdict(controller.state)}
            )
            while True:
                await socket.receive_text()
        except WebSocketDisconnect:
            pass
        finally:
            sockets.discard(socket)

    return app
