"""Hook PreToolUse (Bash) del tester: solo le deja ejecutar los tests.

Permite únicamente `python -m unittest` (o `python3`), con argumentos
opcionales sencillos como `-v` o `tests.test_core.SplitTests`. Cualquier
otra cosa se bloquea saliendo con código 2.

Es una lista blanca: no intentamos adivinar qué comandos son peligrosos,
solo aceptamos los que sabemos que son seguros. Por eso los argumentos no
pueden llevar caracteres de shell (; & | > < $ ` comillas, saltos de
línea...): así no cuela `python -m unittest; sed -i ... split_bill/core.py`.

Como en tests_only.py, ante cualquier error el script bloquea (sale con 2):
con otros códigos Claude Code dejaría pasar el comando.

Límite conocido: unittest ejecuta el código de tests/, y ese código lo
escribe el propio tester. Este hook evita que "arregle" la app desde la
terminal, pero no es un sandbox.
"""

import json
import re
import sys

ALLOWED = re.compile(r"python3? -m unittest(?: [\w./:-]+)*")


def block(message):
    print(f"Bloqueado por el hook: {message}", file=sys.stderr)
    sys.exit(2)


def main():
    try:
        data = json.load(sys.stdin)
        command = data.get("tool_input", {}).get("command", "")
    except Exception as exc:
        block(f"no se ha podido leer la entrada del hook ({exc}).")

    if not isinstance(command, str) or not ALLOWED.fullmatch(command.strip()):
        block(
            f"el tester solo puede ejecutar `python -m unittest` (con argumentos "
            f"opcionales como -v o tests.test_core) y ha intentado ejecutar: "
            f"{command!r}. Si has encontrado un fallo en el código, explícalo "
            f"en vez de arreglarlo."
        )

    sys.exit(0)


try:
    main()
except SystemExit:
    raise
except Exception as exc:
    block(f"error inesperado en el hook ({exc}).")
