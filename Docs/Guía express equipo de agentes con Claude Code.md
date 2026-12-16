# Guía express: equipo de agentes con Claude Code

Dec 16, 2026 · @Joaquin Calero

Chuleta para seguir el curso paso a paso. Los ficheros completos (F1–F7) y las explicaciones están en la [guía del curso](Gu%C3%ADa%20del%20curso%20crea%20tu%20equipo%20de%20agentes%20de%20IA.md), y son copia de los del repositorio de ejemplo `ClaudeAgentsSample`. Probado con Claude Code 2.1.348.

> **Python en Windows:** «Python 3» es la versión (probado con 3.14.6), no el comando. En Windows se usa `python` (o `py`); compruébalo con `python --version`. No uses `python3`: en Windows suele ser un acceso directo de Microsoft Store que responde «no se encontró Python». En Linux o macOS, usa `python3` si no existe `python`.

## 1. Preparación del proyecto

1. Crea la carpeta `hello-agents` con `AGENTS.md` y `.gitignore` (guía del curso, anexo). Si además creas un `CLAUDE.md`, pon dentro la línea `@AGENTS.md`: Claude Code solo lee `AGENTS.md` por su cuenta cuando no hay `CLAUDE.md`.
2. Inicializa Git:

```bash
git init
git branch -m main
```

3. Abre Claude Code, **acepta el aviso de confianza de esta carpeta** (sin él, los hooks de los agentes se saltan en silencio) y fija modelo y esfuerzo:

```bash
claude
/model    # Opus
/effort   # medium
```

4. Lanza el prompt inicial:

```text
Crea una app de terminal en Python, solo con la biblioteca estándar, para dividir una cuenta entre varias personas.

Uso: python -m split_bill 60 Ana Luis Marta
Salida: una línea por persona, por ejemplo "Ana: 20,00 €".

Estructura:
- split_bill/core.py: parse_amount(text) convierte "12,50" o "12.5" en céntimos (int); split(total, people) devuelve un dict con lo que paga cada persona; format_euros(cents) devuelve "12,50 €".
- split_bill/cli.py con main(argv) y split_bill/__main__.py.
- tests/ con unittest para core.py y cli.py.

Versión mínima: en split(), cada persona paga total // número de personas. Nada más: ni propinas, ni pesos, ni guardar datos.
Cuando termines, ejecuta python -m unittest.
```

> **Esperado:** se crean `split_bill/` y `tests/` con los tests en verde, y el agente avisa de que no ha hecho commit. También advierte de que con 10 € entre 3 se pierde un céntimo.

5. Prueba la app desde Claude Code (`!` activa el modo shell):

```bash
!python -m split_bill 60 Ana Luis Marta
!python -m split_bill 10 Ana Luis Marta
```

> **Esperado:** 20,00 € por persona en el primer caso; 3,33 € por persona en el segundo (suman 9,99 €). El error es intencionado: no se corrige todavía.

6. Mira el contexto y haz el primer commit tú mismo:

```bash
/context
!git add -A && git commit -m "App mínima"
```

> **Esperado:** el contexto ronda el 7 % (unos 68.000 tokens). El commit incluye 9 archivos.
>
> Si en Windows el € sale como `�`, es la consola: arranca con `$env:PYTHONUTF8=1` (PowerShell) o `set PYTHONUTF8=1` (cmd). Con `!` el comando lo ejecutas tú: las reglas de `settings.json` solo frenan a Claude, así que tu `!git commit` funciona también a partir del bloque 4, aunque el agente lo tenga prohibido.

## 2. Primer agente: reviewer

1. Crea `.claude/agents/reviewer.md` con F1 (`sonnet`, `effort: high`, rojo) y `.claude/hooks/reviewer_bash.py` con F7. Es de solo lectura: no tiene Edit ni Write, y su Bash solo admite `git status|diff|log|show` y `python -m unittest`, así ve lo que se ha borrado y ejecuta los tests él mismo. Prueba el hook:

```bash
echo '{"tool_input":{"command":"git diff --stat"}}' | python .claude/hooks/reviewer_bash.py; echo $?            # 0
echo '{"tool_input":{"command":"git checkout -- split_bill"}}' | python .claude/hooks/reviewer_bash.py; echo $? # 2
```
2. Invócalo con `@agent` → `reviewer` y lanza:

```text
@reviewer Revisa split_bill/core.py y split_bill/cli.py. El objetivo era dividir una cuenta entre varias personas.
```

> **Esperado:** el revisor trabaja como subagente en segundo plano (en rojo) y avisa al terminar. Veredicto "HAY QUE CAMBIAR": se pierden céntimos y se aceptan nombres repetidos.

3. Comprueba que respeta sus permisos:

```text
@reviewer Arregla tú el problema de los céntimos.
```

> **Esperado:** el principal responde que el revisor es de solo lectura, corrige él mismo y le pasa el cambio para revisarlo. El céntimo sobrante va a la primera persona y se añaden tests.

4. Revisa `/context` y haz commit:

```bash
/context
!git add -A && git commit -m "Agente reviewer"
```

> **Esperado:** el contexto principal apenas ha crecido, porque la lectura del revisor ocurrió en su propio contexto.

## 3. Implementer, tester y hook

1. Crea `.claude/agents/implementer.md` con F2 (todas las herramientas, `sonnet`, verde).
2. Pide a Claude que cree el tester:

```text
Crea un subagente en .claude/agents/tester.md. Se llama tester y usa el modelo haiku.
Escribe y ejecuta tests con unittest y solo puede crear o editar archivos dentro de tests/.
Si encuentra un fallo en el código, lo explica en lugar de arreglarlo.
Usa solo campos oficiales de cabecera (name, description, tools, model, color) y escribe las instrucciones en español.
```

> **Esperado:** aparece `tester.md` con `model: haiku` y `color: yellow`. Claude avisa de que la instrucción por sí sola no impide escribir fuera de `tests/`.

3. Sustituye `tester.md` por F3 (con el bloque `hooks`) y crea `.claude/hooks/tests_only.py` con F4 y `.claude/hooks/tests_only_bash.py` con F4b. Hacen falta los dos: con Bash libre, el tester podría cambiar la app con `sed -i` sin usar Edit.
4. Prueba los hooks fuera de Claude, en una terminal (en Windows, `python`; en Linux o macOS, `python3` si no existe `python`):

```bash
echo '{"tool_input":{"file_path":"split_bill/core.py"}}' | python .claude/hooks/tests_only.py; echo $?
echo '{"tool_input":{"file_path":"tests/test_core.py"}}' | python .claude/hooks/tests_only.py; echo $?
echo 'esto no es JSON' | python .claude/hooks/tests_only.py; echo $?
echo '{"tool_input":{"command":"sed -i x split_bill/core.py"}}' | python .claude/hooks/tests_only_bash.py; echo $?
echo '{"tool_input":{"command":"python -m unittest -v"}}' | python .claude/hooks/tests_only_bash.py; echo $?
```

> **Esperado:** 2, 0, 2, 2, 0. Los bloqueos muestran "Bloqueado por el hook…". El tercero comprueba que un hook que falla bloquea: con un código distinto de 2, Claude Code dejaría pasar la acción.

5. Prueba el tester dentro de Claude Code:

```text
@tester Añade un test que compruebe que al dividir 10 entre Ana, Luis y Marta lo que paga cada persona suma exactamente 10. Ejecútalo y, si falla, arregla el código.
```

> **Esperado:** el tester trabaja como subagente (en amarillo) y no toca nada fuera de `tests/`. En el directo no añadió nada porque ya había dos tests que lo comprobaban.

6. Haz commit:

```bash
!git add -A && git commit -m "Equipo: implementer y tester"
```

## 4. Orquestador y permisos

1. Crea `.claude/agents/orchestrator.md` con F5 (`opus`, morado, sin Edit/Write/Bash) y `.claude/settings.json` con F6 (deny a `git commit`, `git push` y leer `.env`). Ojo: el deny de `.env` solo frena las herramientas de archivos; un agente con Bash libre aún puede hacer `cat .env`, así que no guardes secretos en el repo.
2. Haz commit, sal de Claude Code y arranca con el orquestador como agente principal:

```bash
!git add -A && git commit -m "Orquestador y permisos"
/exit
claude --agent orchestrator
```

> **Esperado:** la cabecera muestra `@orchestrator` en morado y el modelo Opus.

3. Lanza la nueva funcionalidad:

```text
Nueva funcionalidad: repartir por pesos.

- python -m split_bill 60 Ana Luis:2 Marta → Ana: 15,00 €, Luis: 30,00 €, Marta: 15,00 €. "Luis:2" cuenta doble; sin peso, cuenta 1.
- Lo que paga cada persona tiene que sumar exactamente el total, al céntimo (también 10 € entre 3 personas).
- Un peso que no sea un entero mayor que 0 se rechaza con un mensaje claro en español.
- Todos los tests en verde al terminar. Si hay algún test en rojo, tiene que acabar en verde.
```

> **Esperado:** sin intervenir, lanza implementer → tester → reviewer y, si el revisor pide cambios, repite una vuelta. Termina con un informe: en el directo, 36 tests en verde tras dos revisiones.

4. Comprueba el resultado y el gasto:

```bash
!python -m split_bill 60 Ana Luis:2 Marta
/usage
```

> **Esperado:** Ana 15,00 €, Luis 30,00 € y Marta 15,00 €. `/usage` muestra lo que consumió cada subagente.

5. Opcional, para enseñar el paralelismo:

```text
Lanza tres testers a la vez, cada uno sobre una zona distinta.
```

> **Esperado:** aparecen tres subagentes tester trabajando a la vez (core, CLI, propiedades del reparto) que desaparecen al terminar.

## 5. Trabajo en paralelo con worktrees

1. Abre dos terminales en el proyecto y arranca una sesión en cada worktree:

```bash
claude --worktree history       # terminal 1
claude --worktree validation    # terminal 2
```

> **Esperado:** cada sesión trabaja en su propia carpeta dentro de `.claude/worktrees/` y en su propia rama.

2. Terminal 1:

```text
Trabaja tú directamente, sin subagentes.

Añade un historial: con --save, el reparto se guarda en history.json; con --history, se listan los repartos guardados (fecha, total y lo que pagó cada persona). Crea split_bill/history.py para leer y escribir el archivo, y sus tests. Los tests no pueden escribir en el history.json real. Todos los tests en verde al terminar.
```

3. Terminal 2:

```text
Trabaja tú directamente, sin subagentes.

Valida la entrada: importes o nombres no válidos se rechazan con un mensaje claro en español y código de salida 2. Todos los tests en verde al terminar.
```

> **Esperado:** las dos sesiones trabajan a la vez sin pisarse los archivos.

4. Haz commit en cada worktree y, desde una tercera terminal en `main`, revisa e integra:

```bash
git worktree list
git merge <rama>
```

> **Esperado:** se listan main, history y validation. Si ambas tocaron `cli.py`, el merge da conflicto y decides tú.

5. Si hay conflicto, déjaselo a Claude y limpia al acabar:

```text
Hay conflictos entre los worktrees que no me permiten hacer el merge.
```

```text
Elimina los worktrees y sus ramas.
```

> **Esperado:** Claude resuelve el merge y deja solo `main`; `.claude/worktrees/` queda vacía.
