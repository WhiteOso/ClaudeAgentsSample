"""Hook PreToolUse del tester: solo le deja escribir dentro de tests/.

Claude Code nos pasa por la entrada estándar un JSON con la herramienta que
se va a usar. Si salimos con código 2, la acción se bloquea y lo que
escribamos en stderr le llega al agente como explicación.

Ojo: con cualquier otro código distinto de 0 y 2 (por ejemplo, 1 si el
script lanza una excepción) Claude Code NO bloquea la acción. Por eso,
ante cualquier error, el script bloquea (sale con 2) en vez de fallar.
"""

import json
import os
import sys


def block(message):
    print(f"Bloqueado por el hook: {message}", file=sys.stderr)
    sys.exit(2)


def main():
    try:
        data = json.load(sys.stdin)
        path = data.get("tool_input", {}).get("file_path", "")
    except Exception as exc:
        block(f"no se ha podido leer la entrada del hook ({exc}).")

    if not path:
        block("la herramienta no indica qué archivo quiere escribir.")

    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    tests_dir = os.path.normcase(os.path.realpath(os.path.join(root, "tests")))
    target = os.path.normcase(os.path.realpath(os.path.join(root, path)))

    try:
        inside = os.path.commonpath([tests_dir, target]) == tests_dir
    except ValueError:
        # Rutas en unidades distintas (Windows) o mezcla de absolutas/relativas.
        inside = False

    if not inside:
        block(
            f"el tester solo puede escribir en tests/ y ha intentado escribir "
            f"en {path}. Explica el fallo en vez de arreglarlo."
        )

    sys.exit(0)


try:
    main()
except SystemExit:
    raise
except Exception as exc:
    block(f"error inesperado en el hook ({exc}).")
