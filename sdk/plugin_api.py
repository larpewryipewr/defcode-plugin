"""Typing helpers for DefCode Plugin API v1.

This file is for static type checking. Plugins do not need to import it at runtime.
"""

from __future__ import annotations

from typing import Callable, Protocol


class DefCodePluginAPI(Protocol):
    def register_command(
        self,
        name: str,
        handler: Callable[[list[str]], object],
        description: str = "",
    ) -> None:
        ...

    def add_system_prompt(self, text: str) -> None:
        ...
