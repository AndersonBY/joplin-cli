from __future__ import annotations

from collections.abc import Mapping
from typing import cast

from joplin_cli.sdk.errors import JoplinApiError
from joplin_cli.sdk.models import GetTransport, JsonObject


def collect_pages(
    http: GetTransport,
    path: str,
    params: Mapping[str, object] | None = None,
    total_limit: int | None = None,
) -> list[JsonObject]:
    items: list[JsonObject] = []
    page = 1

    while total_limit is None or len(items) < total_limit:
        request_params: dict[str, object] = dict(params or {})
        request_params["page"] = page
        response = http.get(path, params=request_params)
        page_items, has_more = _extract_page_data(response)

        remaining = None if total_limit is None else total_limit - len(items)
        items.extend(page_items if remaining is None else page_items[:remaining])

        if not has_more or (total_limit is not None and len(items) >= total_limit):
            break
        page += 1

    return items


def _extract_page_data(response: object) -> tuple[list[JsonObject], bool]:
    if not isinstance(response, dict):
        raise JoplinApiError(
            "Joplin API pagination response was invalid.",
            cause="Expected a response object with items and has_more fields.",
            try_this="Run `joplin-cli doctor` to confirm the local Joplin data API is healthy.",
        )

    response_map = cast(dict[str, object], response)
    page_items = response_map.get("items")
    if not isinstance(page_items, list):
        raise JoplinApiError(
            "Joplin API pagination response was invalid.",
            cause="Expected the response items field to be a list.",
            try_this="Run `joplin-cli doctor` to confirm the local Joplin data API is healthy.",
        )

    has_more = response_map.get("has_more")
    if not isinstance(has_more, bool):
        raise JoplinApiError(
            "Joplin API pagination response was invalid.",
            cause="Expected the response has_more field to be a boolean.",
            try_this="Run `joplin-cli doctor` to confirm the local Joplin data API is healthy.",
        )
    return [cast(JsonObject, item) for item in page_items if isinstance(item, dict)], has_more
