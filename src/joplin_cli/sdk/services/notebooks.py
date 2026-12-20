from __future__ import annotations

from collections.abc import Mapping
from typing import List, cast

from joplin_cli.sdk.models import HttpTransport, JsonObject, Notebook
from joplin_cli.sdk.pagination import collect_pages


class NotebooksService:
    def __init__(self, http: HttpTransport) -> None:
        self._http = http

    def list(self, limit: int | None = None) -> List[Notebook]:
        params = {"limit": limit} if limit is not None else None
        return [self._to_model(item) for item in collect_pages(self._http, "folders", params, limit)]

    def tree(self) -> List[Notebook]:
        return self.list()

    def create(self, title: str, parent_id: str | None = None) -> Notebook:
        payload = _clean_payload({"title": title, "parent_id": parent_id})
        return self._to_model(self._require_object(self._http.post("folders", json=payload)))

    def rename(self, notebook_id: str, title: str) -> Notebook:
        return self._to_model(
            self._require_object(self._http.put(f"folders/{notebook_id}", json={"title": title}))
        )

    def delete(self, notebook_id: str) -> None:
        self._http.delete(f"folders/{notebook_id}")

    def _require_object(self, data: object) -> JsonObject:
        if not isinstance(data, dict):
            raise TypeError(f"Expected JSON object for notebook response, got {type(data).__name__}")
        return cast(JsonObject, data)

    def _to_model(self, data: JsonObject) -> Notebook:
        parent_raw = data.get("parent_id")
        return Notebook(
            id=str(data["id"]),
            title=str(data.get("title", "")),
            parent_id=str(parent_raw) if parent_raw is not None else None,
            raw=data,
        )


def _clean_payload(payload: Mapping[str, object]) -> JsonObject:
    return {key: value for key, value in payload.items() if value is not None}
