from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from typing import Protocol, cast

from joplin_cli.sdk.errors import JoplinConflictError, JoplinValidationError
from joplin_cli.sdk.models import BatchDeleteResult, BatchPreviewItem, Note


class _NotesDeleter(Protocol):
    def delete(self, note_id: str) -> None: ...


class _SearchRunner(Protocol):
    def query(self, query: str) -> Sequence[Mapping[str, object] | Note]: ...


class BatchService:
    def __init__(self, *, notes: _NotesDeleter, search: _SearchRunner, tags: object) -> None:
        self._notes = notes
        self._search = search
        self._tags = tags

    def delete_by_query(
        self,
        query: str,
        *,
        dry_run: bool = False,
        confirm: str | None = None,
        yes: bool = False,
    ) -> BatchDeleteResult:
        query = _validate_query(query)
        matches = self._search.query(query)
        count = len(matches)
        preview = [_preview_note(note) for note in matches]
        token = _confirmation_token(query, preview)
        result: BatchDeleteResult = {
            "query": query,
            "count": count,
            "confirm": token,
            "deleted": False,
            "preview": preview,
        }

        if dry_run:
            return result

        if not yes and confirm != token:
            raise JoplinConflictError(
                "Batch delete requires confirmation.",
                try_this=f"Run a dry run first, then pass confirm={token} or yes.",
                examples=[
                    f"joplin-cli batch delete query={query} dry-run",
                    f"joplin-cli batch delete query={query} confirm={token}",
                ],
            )

        for note in matches:
            self._notes.delete(_note_id(note))

        return {
            "query": query,
            "count": count,
            "confirm": token,
            "deleted": True,
            "preview": preview,
        }


def _note_id(note: Mapping[str, object] | Note) -> str:
    if isinstance(note, Mapping):
        note_map = cast(Mapping[str, object], note)
        return str(note_map["id"])
    return str(note.id)


def _preview_note(note: Mapping[str, object] | Note) -> BatchPreviewItem:
    if isinstance(note, Mapping):
        note_map = cast(Mapping[str, object], note)
        return {"id": str(note_map["id"]), "title": str(note_map.get("title", ""))}
    return {"id": str(note.id), "title": str(note.title)}


def _confirmation_token(query: str, preview: list[BatchPreviewItem]) -> str:
    payload = {
        "query": query,
        "ids": [note["id"] for note in preview],
    }
    digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:12]
    return f"delete-{len(preview)}-notes-{digest}"


def _validate_query(query: str) -> str:
    normalized = query.strip()
    if not normalized:
        raise JoplinValidationError(
            "Missing required parameter: query.",
            try_this="Use query=tag:temporary.",
        )
    return normalized
