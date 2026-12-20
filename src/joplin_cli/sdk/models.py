from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import NotRequired, Protocol, TypedDict

JsonScalar = str | int | float | bool | None
JsonObject = dict[str, object]


class NotebookPayload(TypedDict, total=False):
    id: str
    title: str
    parent_id: str | None


class NotePayload(TypedDict, total=False):
    id: str
    title: str
    body: str
    parent_id: str | None
    is_todo: int
    todo_completed: int


class TagPayload(TypedDict, total=False):
    id: str
    title: str


class ResourcePayload(TypedDict, total=False):
    id: str
    title: str
    mime: str | None
    mime_type: str | None
    size: int | None


class BatchPreviewItem(TypedDict):
    id: str
    title: str


class BatchDeleteResult(TypedDict):
    query: str
    count: int
    confirm: str
    deleted: bool
    preview: list[BatchPreviewItem]


class AuthInspection(TypedDict):
    host: str
    port: int
    token: str
    token_source: str


class StatusReport(TypedDict):
    server: str
    host: str
    port: int
    token: str
    token_source: str
    error: NotRequired[str]


class HttpTransport(Protocol):
    def get(self, path: str, *, params: Mapping[str, object] | None = None) -> object: ...

    def post(
        self,
        path: str,
        *,
        params: Mapping[str, object] | None = None,
        json: object | None = None,
        data: object | None = None,
        files: object | None = None,
    ) -> object: ...

    def put(
        self,
        path: str,
        *,
        params: Mapping[str, object] | None = None,
        json: object | None = None,
        data: object | None = None,
        files: object | None = None,
    ) -> object: ...

    def delete(self, path: str, *, params: Mapping[str, object] | None = None) -> object: ...

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, object] | None = None,
        json: object | None = None,
        data: object | None = None,
        files: object | None = None,
    ) -> object: ...

    def raw(self, path: str, *, params: Mapping[str, object] | None = None) -> bytes: ...


@dataclass
class Notebook:
    id: str
    title: str
    parent_id: str | None = None
    raw: JsonObject | None = field(default=None, repr=False)


@dataclass
class Note:
    id: str
    title: str
    body: str = ""
    parent_id: str | None = None
    is_todo: int = 0
    todo_completed: int = 0
    raw: JsonObject | None = field(default=None, repr=False)


@dataclass
class Tag:
    id: str
    title: str
    raw: JsonObject | None = field(default=None, repr=False)


@dataclass
class Resource:
    id: str
    title: str
    mime: str | None = None
    size: int | None = None
    raw: JsonObject | None = field(default=None, repr=False)
