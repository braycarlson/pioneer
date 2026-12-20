from __future__ import annotations

from typing import Protocol


class MenuParent(Protocol):
    def on_preview(self, signal: str) -> None: ...
