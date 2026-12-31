from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class MenuParent(Protocol):
    def on_preview(self, signal: str) -> None: ...
