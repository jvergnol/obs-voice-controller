# Contributing

Install uv and a supported Python, then run `uv sync --locked --extra voice` and `make lint typecheck test`. Update `uv.lock` with `uv lock` when dependency declarations change. Add tests for behavioral changes. Never commit microphone recordings, downloaded models, secrets, proprietary assets, or virtual environments.
