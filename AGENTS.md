# joplin-cli Agent Map

Agent-friendly single-shot Python CLI and typed SDK for controlling a local Joplin Desktop instance via the Joplin Web Clipper REST API.

## Repository Layout
- `src/joplin_cli/sdk/`: Typed SDK (`client.py`, `http.py`, `auth.py`, `config.py`, `models.py`, `pagination.py`, `errors.py`) and resource services (`services/{notes,notebooks,tags,todos,resources,search,batch}.py`).
- `src/joplin_cli/cli/`: Typer CLI entrypoint (`app.py`), command modules (`commands/`), output renderers (`output.py`), argument parsing (`params.py`), and diagnostics (`diagnostics.py`).
- `tests/sdk/` & `tests/cli/`: 16 pytest files covering auth, HTTP, pagination, all services, and CLI commands via `httpx.MockTransport`.

## Engineering Rules
- Use `TypedDict` / `Protocol` / `JsonObject` contracts from `sdk/models.py` across SDK and CLI layers; avoid untyped `Any` payloads.
- Always sanitize Joplin API tokens before formatting error messages (`JoplinHttpClient._sanitize_token`).
- Keep commands single-shot and deterministic with structured error exits (`JoplinError` -> `render_error`).
- Keep `README.md` and `README_ZH.md` synchronized for public CLI changes.

## Commands
- Run full test suite: `uv run pytest`
- Lint: `uv run ruff check src tests`
- CLI entry: `uv run joplin-cli doctor`
