from __future__ import annotations

from typing import List, cast

from joplin_cli.sdk.models import HttpTransport, JsonObject, Note, Tag
from joplin_cli.sdk.pagination import collect_pages
from joplin_cli.sdk.services._pagination import api_page_limit


class TagsService:
    def __init__(self, http: HttpTransport) -> None:
        self._http = http

    def list(self, limit: int | None = None) -> List[Tag]:
        params = {"limit": api_page_limit(limit)}
        return [self._to_model(item) for item in collect_pages(self._http, "tags", params, limit)]

    def create(self, title: str) -> Tag:
        data = self._http.post("tags", json={"title": title})
        if not isinstance(data, dict):
            raise TypeError(f"Expected JSON object for tag response, got {type(data).__name__}")
        return self._to_model(cast(JsonObject, data))

    def notes(self, tag_id: str, limit: int | None = None) -> List[Note]:
        params = {"limit": api_page_limit(limit)}
        return [
            self._note_to_model(item)
            for item in collect_pages(self._http, f"tags/{tag_id}/notes", params, limit)
        ]

    def add_to_note(self, tag_id: str, note_id: str) -> None:
        self._http.post(f"tags/{tag_id}/notes", json={"id": note_id})

    def remove_from_note(self, tag_id: str, note_id: str) -> None:
        self._http.delete(f"tags/{tag_id}/notes/{note_id}")

    def _to_model(self, data: JsonObject) -> Tag:
        return Tag(id=str(data["id"]), title=str(data.get("title", "")), raw=data)

    def _note_to_model(self, data: JsonObject) -> Note:
        parent_raw = data.get("parent_id")
        is_todo_raw = data.get("is_todo", 0)
        completed_raw = data.get("todo_completed", 0)
        return Note(
            id=str(data["id"]),
            title=str(data.get("title", "")),
            body=str(data.get("body", "")),
            parent_id=str(parent_raw) if parent_raw is not None else None,
            is_todo=int(is_todo_raw) if isinstance(is_todo_raw, int | float | str) and is_todo_raw != "" else 0,
            todo_completed=(
                int(completed_raw)
                if isinstance(completed_raw, int | float | str) and completed_raw != ""
                else 0
            ),
            raw=data,
        )
