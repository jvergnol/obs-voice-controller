"""Exercise the actual WebSocket transport used by the installed server."""

import asyncio
import json
import socket
import threading
import time

import uvicorn
import websockets

from obs_voice_controller.app import create_app


def test_live_websocket_receives_command():
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind(("127.0.0.1", 0))
    listener.listen(8)
    port = listener.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(create_app(), log_level="error"))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]})
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started and time.monotonic() < deadline:
            time.sleep(0.01)
        assert server.started

        async def check():
            async with websockets.connect(f"ws://127.0.0.1:{port}/ws") as ws:
                assert (
                    json.loads(await asyncio.wait_for(ws.recv(), 2))["status"]
                    == "connected"
                )
                # Send a simulated command through the same HTTP interface as the dashboard.
                import httpx

                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"http://127.0.0.1:{port}/api/command",
                        json={"text": "nivel dos"},
                    )
                assert response.json()["state"]["level"] == 2
                assert (
                    json.loads(await asyncio.wait_for(ws.recv(), 2))["state"]["level"]
                    == 2
                )

        asyncio.run(check())
    finally:
        server.should_exit = True
        thread.join(timeout=5)
        listener.close()
        assert not thread.is_alive()
