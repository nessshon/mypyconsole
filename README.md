# mypyconsole

A Python library for adding an interactive console to an application.

- **Menu system** — register commands with a keyword, handler, and description; looked up on each input
- **Tab completion** — built-in via `readline`; completes any registered command keyword
- **History** — last 100 commands kept in memory; optionally persisted to `local.db` across restarts
- **Error isolation** — exceptions in command handlers are caught and printed without crashing the loop
- **mypylib integration** — pass a `MyPyClass` instance to persist history automatically

---

### Quick start

```python
from mypyconsole import MyPyConsole

console = MyPyConsole()


def configure() -> None:
    console.name = "myapp"
    console.add_item("status", cmd_status, "Show application status")
    console.add_item("restart", cmd_restart, "Restart the service", usage="<service>")


def cmd_status(args: list) -> None:
    print("running")


def cmd_restart(args: list) -> None:
    service = args[0] if args else None
    print(f"restarting {service}")


if __name__ == "__main__":
    configure()
    console.run()
```

---

### Configuration reference

| Attribute        | Type                    | Default                         | Description                                              |
|------------------|-------------------------|---------------------------------|----------------------------------------------------------|
| `name`           | `str`                   | `"console"`                     | Prompt prefix shown as `name> `                          |
| `color`          | `str`                   | `GREEN`                         | ANSI color code applied to the prompt                    |
| `hello_text`     | `str`                   | `"Welcome to the console…"`     | Message printed on startup                               |
| `unknown_cmd`    | `str`                   | `"Unknown command"`             | Message printed when no command matches                  |
| `debug`          | `bool`                  | `False`                         | If `True`, exceptions in handlers propagate instead of being caught |
| `start_function` | `Callable[[], None]`    | `None`                          | Called once after startup, before the input loop begins  |
| `local`          | `MyPyClass` or `None`   | `None`                          | If set, history is loaded from and saved to `local.db`   |

---

### API reference

#### `MyPyConsole()`

```python
console = MyPyConsole()
```

Four commands are registered automatically: `help`, `clear`, `history`, `exit`.

---

#### Registering commands

```python
console.add_item(cmd, func, desc)
console.add_item(cmd, func, desc, usage="<arg>")   # usage shown in help
```

Command handler signature:

```python
def my_cmd(args: list[str]) -> None:
    ...
```

`args` is a list of whitespace-separated tokens after the command keyword.

---

#### Running

```python
console.run()                                      # start the input loop
console.start_function = fn                        # called once before the loop starts
```

---

#### mypylib integration

```python
from mypylib import MyPyClass
from mypyconsole import MyPyConsole

local = MyPyClass(__file__)
console = MyPyConsole()
console.local = local                              # history is now persisted in local.db["console_history"]

local.run()
console.run()
```

---

### Built-in commands

| Command   | Description                        |
|-----------|------------------------------------|
| `help`    | Print all registered commands      |
| `clear`   | Clear the terminal screen          |
| `history` | Print the last 100 commands        |
| `exit`    | Exit the application               |
