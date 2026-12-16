"""Hook PreToolUse (Bash) del reviewer: solo comandos de lectura.

El reviewer necesita ver el diff (para detectar también lo que se ha
borrado) y ejecutar los tests sin fiarse de nadie. Este hook le deja
ejecutar únicamente:

- git status | diff | log | show, con argumentos sencillos
  (por ejemplo: git diff --stat, git log -n 5, git show HEAD~1).
- python -m unittest (o python3), con argumentos sencillos.

Cualquier otra cosa se bloquea saliendo con código 2. Es una lista blanca:
los argumentos no pueden llevar caracteres de shell (; & | > < $ ` comillas,
saltos de línea...), así que no cuela `git diff; rm ...`.

Además se rechaza --output (git diff/log/show --output=archivo escribe un
archivo) y --ext-diff (ejecuta un programa externo).

Como en los hooks del tester, ante cualquier error el script bloquea
(sale con 2): con otros códigos Claude Code dejaría pasar el comando.
"""

import json
import re
import sys

ARG = r"[\w./:=@^~-]+"
ALLOWED = [
    re.compile(rf"git(?: --no-pager)? (?:status|diff|log|show)(?: {ARG})*"),
    re.compile(r"python3? -m unittest(?: [\w./:-]+)*"),
]
FORBIDDEN_ARGS = ("--output", "--ext-diff")


def block(message):
    print(f"Bloqueado por el hook: {message}", file=sys.stderr)
    sys.exit(2)


def is_allowed(command):
    if not any(pattern.fullmatch(command) for pattern in ALLOWED):
        return False
    return not any(arg.startswith(FORBIDDEN_ARGS) for arg in command.split())


def main():
    try:
        data = json.load(sys.stdin)
        command = data.get("tool_input", {}).get("command", "")
    except Exception as exc:
        block(f"no se ha podido leer la entrada del hook ({exc}).")

    if not isinstance(command, str) or not is_allowed(command.strip()):
        block(
            f"el reviewer solo puede ejecutar git status/diff/log/show y "
            f"python -m unittest, con argumentos sencillos, y ha intentado "
            f"ejecutar: {command!r}. Eres de solo lectura: describe el "
            f"problema en vez de arreglarlo."
        )

    sys.exit(0)


try:
    main()
except SystemExit:
    raise
except Exception as exc:
    block(f"error inesperado en el hook ({exc}).")
