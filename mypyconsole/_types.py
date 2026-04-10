from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable


class MyPyConsoleItem:
    """A single command entry in the console menu.

    :param cmd: Command name the user types.
    :param func: Callable to execute when the command is entered.
    :param desc: Short description shown in help output.
    :param usage: Optional usage hint (e.g. ``<arg1> <arg2>``).
    """

    def __init__(
        self,
        cmd: str,
        func: Callable[..., Any],
        desc: str,
        usage: str = "",
    ) -> None:
        self.cmd = cmd
        self.func = func
        self.desc = desc
        self.usage = usage
