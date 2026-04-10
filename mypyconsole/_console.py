from __future__ import annotations

import readline
import subprocess
import sys
from collections import deque
from typing import TYPE_CHECKING, Any, NoReturn

from ._types import MyPyConsoleItem

if TYPE_CHECKING:
    from collections.abc import Callable


class MyPyConsole:
    """Interactive console framework with command registration.

    Provides a REPL-style console with tab-completion, command history,
    built-in help, and optional history persistence.
    """

    RED = "\033[31m"
    GREEN = "\033[92m"
    ENDC = "\033[0m"

    DEFAULT_NAME = "console"
    DEFAULT_HELLO_TEXT = (
        "Welcome to the console. Enter 'help' to display the help menu."
    )
    DEFAULT_UNKNOWN_CMD = "Unknown command"

    def __init__(self) -> None:
        self.debug = False

        self.name = self.DEFAULT_NAME
        self.color = self.GREEN

        self.unknown_cmd = self.DEFAULT_UNKNOWN_CMD
        self.hello_text = self.DEFAULT_HELLO_TEXT

        self.start_function: Callable[[], None] | None = None
        self.menu_items: list[MyPyConsoleItem] = []
        self.history: deque[str] = deque(maxlen=100)
        self.local: Any = None

        self.add_item("help", self.help, "Print help text")
        self.add_item("clear", self.clear, "Clear console")
        self.add_item("history", self.print_history, "Print last commands")
        self.add_item("exit", self.exit, "Exit from application")

        readline.parse_and_bind("tab: complete")
        readline.set_completer(self.readline_completer)

    def readline_completer(self, text: str, state: int) -> str | None:
        """Provide tab-completion candidates for readline.

        :param text: Current input prefix.
        :param state: Completion index requested by readline.
        :return: Matching command or ``None``.
        """
        commands = [item.cmd for item in self.menu_items if item.cmd.startswith(text)]
        if state < len(commands):
            return commands[state]
        return None

    def add_item(
        self,
        cmd: str,
        func: Callable[..., Any],
        desc: str,
        usage: str = "",
    ) -> None:
        """Register a new command in the console menu.

        :param cmd: Command name the user will type.
        :param func: Function to call; receives ``list[str]`` of arguments.
        :param desc: Short description for the help listing.
        :param usage: Optional usage hint shown next to the command.
        """
        item = MyPyConsoleItem(cmd, func, desc, usage)
        self.menu_items.append(item)

    def add_history_item(self, item: str) -> None:
        """Append a command to the history buffer and persist if possible.

        :param item: Command string to record.
        """
        self.history.append(item)
        if self.local is not None:
            try:
                self.local.db["console_history"] = list(self.history)
                self.local.save()
            except (AttributeError, TypeError, KeyError):
                pass

    def user_worker(self) -> str:
        """Read one line of input from the user.

        :return: Raw input string.
        """
        try:
            result = input(f"{self.color}{self.name}> {self.ENDC}")
        except (KeyboardInterrupt, EOFError):
            self.exit()
        return result

    def get_cmd_from_user(self) -> None:
        """Parse and execute a single command from user input."""
        result = self.user_worker()
        if not result.strip():
            return
        self.add_history_item(result)
        result_list = result.split()
        cmd = result_list[0] if result_list else None
        args = result_list[1:]
        for item in self.menu_items:
            if cmd == item.cmd:
                if self.debug:
                    item.func(args)
                else:
                    self._try(item.func, args)
                print()
                return
        if cmd is not None:
            print(self.unknown_cmd)

    def _try(self, func: Callable[..., Any], args: list[str]) -> None:
        """Call *func* and print any exception in red.

        :param func: Function to invoke.
        :param args: Arguments forwarded to *func*.
        """
        try:
            func(args)
        except Exception as err:
            print(f"{self.RED}Error: {err}{self.ENDC}")

    def help(self, _args: list[str] | None = None) -> None:
        """Print all registered commands with descriptions."""
        index_list = [len(item.cmd) + len(item.usage) + 1 for item in self.menu_items]
        index = max(index_list) + 1
        for item in self.menu_items:
            cmd_text = (item.cmd + " " + item.usage).ljust(index)
            print(cmd_text, item.desc)

    def print_history(self, _args: list[str] | None = None) -> None:
        """Print numbered command history."""
        for i, cmd in enumerate(self.history):
            print(f"{i + 1}  {cmd}")

    @staticmethod
    def clear(_args: list[str] | None = None) -> None:
        """Clear the terminal screen."""
        subprocess.run(["clear"], check=False)

    @staticmethod
    def exit(_args: list[str] | None = None) -> NoReturn:
        """Print goodbye message and terminate the process."""
        print("Bye.")
        sys.exit()

    def run(self) -> None:
        """Start the interactive console REPL loop."""
        print(self.hello_text)
        if self.start_function:
            self.start_function()
        if self.local is not None:
            try:
                self.history.extend(self.local.db.get("console_history", []))
                for item in self.history:
                    readline.add_history(item)
            except (AttributeError, TypeError, KeyError):
                pass
        while True:
            self.get_cmd_from_user()
