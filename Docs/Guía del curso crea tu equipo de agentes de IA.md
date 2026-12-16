# Guía del curso: crea tu equipo de agentes de IA

Dec 15, 2026 · @Joaquin Calero

## Ficha del curso

Los asistentes salen sabiendo montar un equipo de cuatro agentes (orquestador, implementador, tester y revisor) y, sobre todo, sabiendo cuándo no merece la pena hacerlo.

Guía basada en el taller en directo de MoureDev (Brais Moure) del 10/12/2026, «Build Your Own AI Agent Team with Claude Code, OpenCode, and Codex», y en sus diapositivas. El curso se centra en Claude Code, la herramienta en la que se impartirá. Los ficheros del anexo son los del repositorio de ejemplo (`ClaudeAgentsSample`): parten de los del vídeo y están reforzados (hooks que también limitan Bash y bloquean ante cualquier error, un revisor que lee el diff y ejecuta los tests, y salida literal de los tests en cada informe). Están probados con Claude Code 2.1.348; pruébalos en tu versión antes de impartir.

| Aspecto | Detalle |
| --- | --- |
| Duración del vídeo original | \~2 h |
| Duración recomendada del curso | 3–4 h con práctica (teoría 30 min, práctica guiada 2 h, ejercicios 1 h) |
| Herramienta principal | Claude Code (plan Pro o superior) |
| Alternativas | OpenCode (modelos gratuitos) y Codex (incluido en ChatGPT Free y Go, con límites) |
| Requisitos | Python 3 (probado con 3.14.6), Git, una terminal y una carpeta vacía |
| Proyecto práctico | Split Bill: app de terminal en Python para repartir una cuenta entre varias personas |

> **Python 3 es la versión, no el comando.** En Windows el comando es `python` (o el lanzador `py`); compruébalo con `python --version`. No uses `python3` en Windows: aunque exista, suele ser un acceso directo de Microsoft Store que no ejecuta Python y responde «no se encontró Python». En Linux o macOS suele ser al revés: `python3`. Esta guía usa `python` en todos los comandos; si estás en Linux o macOS, cámbialo por `python3` donde haga falta.

**Agenda**

1. Conceptos: contexto, agente, subagente, orquestador y coste
2. Proyecto desde cero y primer agente (reviewer)
3. Equipo completo: implementer, tester y hooks
4. Orquestador y permisos
5. Cuándo no usar subagentes
6. Trabajo en paralelo con worktrees
7. Otras herramientas (opcional, 5 min)
8. Seis reglas y ejercicios

**Idea fuerza del curso:** las herramientas cambian, los fundamentos no. Quien entiende contexto, permisos y encargos puede montar el equipo en cualquier herramienta.

## Bloque 1: conceptos (30 min)

Con tres ideas se entiende todo lo demás: el contexto es finito, un agente son cuatro piezas y un subagente solo sabe lo que le envías.

### El contexto es tu mesa de trabajo

- El contexto contiene las instrucciones del agente, toda la conversación, cada archivo leído, la salida de cada comando y lo que devuelve cada subagente.
- Lo que no está en el contexto, para el modelo no existe.
- Cuanto más lleno está, más cara es cada respuesta y peor razona el modelo. Muchas «alucinaciones» y planes agotados vienen de un contexto mal gestionado.
- Un subagente nuevo empieza con el contexto vacío. Al terminar, solo vuelve su resultado y su contexto se descarta.

> Nota para impartir: en Claude Code, enseña `/context` en vivo. Muestra qué parte ocupan el system prompt, las herramientas y los MCP, y qué parte la conversación.

### Un agente son cuatro piezas

| Pieza | Qué es | Ejemplo |
| --- | --- | --- |
| Modelo | El cerebro; se elige por agente | Haiku, Sonnet, Opus |
| Herramientas | Lo que puede hacer en el entorno | Leer, buscar, editar, ejecutar comandos |
| Instrucciones | Qué hace y cuándo usarlo: la descripción del puesto | «Eres el revisor de…» |
| Permisos | Qué puede, qué debe preguntar y qué tiene prohibido | Sin Edit; deny a `git push` |

### Un subagente no ve tu conversación

Es como un compañero que no estuvo en la reunión: solo sabe lo que pone en el encargo. Para el curso es la idea más importante.

### El orquestador decide, no programa

- Nivel 1: tú eres el orquestador y vas llamando a cada agente.
- Nivel 2: un agente «jefe de equipo» planifica y reparte. Tú solo hablas con él.
- El orquestador no tiene Edit, Write ni Bash. Su flujo es implementer → tester → reviewer, y luego informa.

### Más agentes no es gratis

Según la investigación de Anthropic que cita el taller:

- Un agente gasta unas 4 veces más tokens que un chat.
- Un sistema multiagente gasta unas 15 veces más que un chat.
- En el caso de un cliente, un solo agente bien montado fue 2 veces más rápido.

> Nota para impartir: pregunta a la sala «¿de verdad os hacen falta 15 agentes?». El equipo del curso son solo cuatro.

## Bloque 2: proyecto práctico Split Bill (20 min)

El proyecto es deliberadamente mínimo: una app de consola que reparte un importe entre varias personas. Así la atención está en los agentes y no en la app.

**Pasos**

1. Crea la carpeta `hello-agents`.
2. Crea `AGENTS.md` con las reglas del proyecto (ver anexo). Es el formato que comparten varias herramientas de IA. Ojo: Claude Code solo lee `AGENTS.md` por su cuenta si el proyecto **no** tiene `CLAUDE.md`. Si creas también un `CLAUDE.md` (por ejemplo con `/init`), impórtalo desde él con una línea `@AGENTS.md` (anexo). Si no, Claude Code ignora las reglas de `AGENTS.md`. Compruébalo con `/memory`.
3. Crea `.gitignore` (caché de Python, `.claude/settings.local.json`, `.claude/worktrees/` y `history.json`, el archivo que creará el ejercicio de worktrees).
4. `git init` y renombra la rama a `main`. (`git branch -m main`)
5. Abre `claude`, acepta el aviso de confianza de **esta** carpeta y comprueba el modelo con `/model`. Es obligatorio: sin ese aviso aceptado, Claude Code se salta en silencio los hooks de los agentes del proyecto (el tester y el revisor funcionarían, pero sin sus restricciones). Tampoco basta con haber confiado en una carpeta padre, y en una sesión `claude -p` no se ejecutan nunca. El aviso solo queda en el log de depuración.
6. Lanza el prompt inicial (anexo, P1).
7. Prueba desde Claude Code con `!` (modo shell): `python -m split_bill 60 Ana Luis Marta` devuelve 20 € por persona.
8. Haz el primer commit tú mismo. El agente tiene prohibido hacer commit o push (en `AGENTS.md` y, desde el bloque de permisos, también en `settings.json`). Con `!` el comando lo ejecutas tú, sin pasar por Claude: las reglas de `settings.json` solo frenan a Claude, así que tu `!git commit` y tu `!git push` funcionan aunque el agente los tenga prohibidos (comprobado con Claude Code 2.1.348).

**El error del céntimo (déjalo a propósito)**

Con `python -m split_bill 10 Ana Luis Marta` salen 3,33 € por persona y se pierde un céntimo. No lo corrijas todavía: es el error que encontrará el revisor en el bloque siguiente. El error está garantizado porque P1 pide expresamente la «versión mínima» con `total // número de personas`; sin esa frase, el modelo puede repartir bien a la primera y el revisor no tendría nada que encontrar.

> Nota para impartir: si en Windows el símbolo € sale como `�`, es la codificación de la consola, no la app. Arranca la terminal con `set PYTHONUTF8=1` (cmd) o `$env:PYTHONUTF8=1` (PowerShell).

> Nota para impartir: enseña `/context` después del primer prompt. En el directo, el contexto ya estaba al 7 % (68.000 tokens) solo por crear la app. Ese número es la referencia para comparar después con subagentes.

## Tu primer agente: el reviewer (25 min)

Crear un agente consiste en escribir un fichero Markdown con una cabecera YAML y un prompt. El revisor es el mejor primero: solo lee, así que no puede romper nada.

**Dónde va:** `.claude/agents/reviewer.md` es a nivel de proyecto (la opción del curso). La alternativa es `~/.claude/agents/`, a nivel de usuario, y lo hace disponible en todos tus proyectos.

**Campos de la cabecera**

| Campo | Para qué sirve | Valor en el reviewer |
| --- | --- | --- |
| `name` | Nombre con el que se invoca | `reviewer` |
| `description` | Cuándo usarlo. Claude la lee para decidir si le delega trabajo | Revisor independiente de solo lectura |
| `tools` | Herramientas permitidas, es decir, sus permisos | `Read, Grep, Glob, Bash` (sin Edit ni Write) |
| `model` | Modelo del agente | `sonnet` |
| `effort` | Esfuerzo de razonamiento del modelo | `high` |
| `color` | Color para identificarlo en la interfaz | `red` |
| `hooks` | Scripts que se ejecutan antes o después de usar una herramienta | `reviewer_bash.py` antes de cada Bash |

El cuerpo del fichero son las instrucciones: qué recibe, qué busca y en qué orden, cómo responde y qué no hace («no reescribes código»). El fichero completo está en el anexo (F1).

**Solo lectura no significa sin Bash.** Un revisor con solo `Read, Grep, Glob` lee los archivos tal como quedan, pero no ve lo que se ha **borrado** (una validación o un test que desaparece). Tampoco puede ejecutar los tests y tiene que fiarse de lo que le cuenten. Por eso el revisor del repo tiene Bash, pero un hook (`reviewer_bash.py`, anexo F7) solo le deja ejecutar `git status|diff|log|show` y `python -m unittest`. El diff se calcula contra el último commit, así que **haz commit al terminar cada bloque**: si no, el revisor ve todo el proyecto como cambio nuevo.

Si prefieres empezar sin hooks, la primera versión puede ser `tools: Read, Grep, Glob` y añadir Bash con el hook en el bloque siguiente, cuando ya se han explicado los hooks.

**Cómo usarlo**

1. Escribe `@agent` y elige `reviewer`, o pídeselo en lenguaje natural.
2. Lanza el encargo P2 del anexo.
3. El agente principal lo ejecuta como subagente en segundo plano. Puedes seguir trabajando y te avisa al terminar.
4. Resultado del directo: «hay que cambiar», con dos hallazgos, el céntimo perdido y los nombres repetidos.

**Demostración clave: el permiso se respeta**

Pide al revisor que arregle el céntimo (P3). Como no tiene Edit, el agente principal hace el cambio y luego se lo pasa al revisor para que lo revise. El céntimo sobrante va a la primera persona y se añaden tests.

> Nota para impartir: vuelve a enseñar `/context`. Toda la lectura que hizo el revisor no ha llenado el contexto principal, porque trabajó en el suyo propio.

## El equipo: implementer, tester y hooks (35 min)

Una instrucción es un consejo; un hook es una regla. Los modelos no son deterministas: lo que de verdad no puede pasar se bloquea con configuración.

### Implementer

- Es el único agente que programa, así que tiene todas las herramientas: Read, Grep, Glob, Edit, Write y Bash.
- En el curso usa `sonnet` para ir rápido. En un proyecto real conviene `opus`, porque comete menos errores.
- Instrucciones con estructura de entrada → reglas → salida. Recibe un encargo concreto, toca solo los archivos indicados (si necesita tocar otro, se para y lo explica), respeta `AGENTS.md`, ejecuta los tests y no hace commit ni push. Al terminar devuelve los archivos cambiados, las decisiones que tomó sin que se las pidieran y la **salida literal** de `python -m unittest` (`Ran N tests` y `OK` o `FAILED`), no un «todo en verde».
- Fichero completo: anexo, F2.

### Tester: créalo con la propia IA

No hace falta escribir los agentes a mano. Pídeselo a Claude Code con el prompt P4 del anexo, indicando el nombre, el modelo (`haiku`), las reglas y los campos oficiales de la cabecera. Fichero de referencia: anexo, F3.

### Hooks: el tester solo escribe en tests/

| Instrucción (tester.md) | Hook (tests\_only.py y tests\_only\_bash.py) |
| --- | --- |
| Va en el texto del agente | Se ejecuta antes de cada Edit, Write o Bash |
| «Solo escribe en tests/» | Fuera de tests/, o con un comando que no sea `python -m unittest`, sale con código 2 |
| Si se lía o se lo piden, se la salta | La acción se bloquea |
| Ayuda, pero no garantiza nada | No se negocia: es la ley |

**Un hook por cada camino.** El tester necesita Bash para ejecutar los tests, pero con Bash también podría cambiar la app sin usar Edit: `sed -i ... split_bill/core.py` o `echo ... > split_bill/core.py`. Un hook solo para `Edit|Write` deja esa puerta abierta. Por eso hay un segundo hook, con matcher `Bash`, que funciona como lista blanca: solo acepta `python -m unittest` con argumentos sencillos y rechaza cualquier carácter de shell (`; & | > <` …).

**Un hook que falla tiene que bloquear.** Claude Code solo bloquea la acción si el hook sale con código **2**. Si el script lanza una excepción, Python sale con código 1 y la acción **se ejecuta**. Ejemplos reales: un JSON mal formado, o en Windows una ruta en otra unidad (`os.path.commonpath` lanza `ValueError`). Los hooks del anexo envuelven todo en un `try` y, ante cualquier error, salen con 2.

1. Añade `hooks` → `PreToolUse` a la cabecera del tester con dos matchers: `Edit|Write` y `Bash` (anexo, F3).
2. Crea `.claude/hooks/tests_only.py` (anexo, F4). Lee el JSON de la acción, mira la ruta y bloquea si está fuera de `tests/`.
3. Crea `.claude/hooks/tests_only_bash.py` (anexo, F4b). Lee el comando y bloquea todo lo que no sea `python -m unittest`.
4. Pruébalos fuera de Claude pasándoles un JSON a mano (comandos en el anexo): una ruta de fuera o un `sed` se bloquean con código 2; una ruta de `tests/` o `python -m unittest` terminan con 0.
5. Pruébalo dentro con P5. En el directo, el tester comprobó que ya existían tests equivalentes y no tocó nada fuera de `tests/`.

> Nota para impartir: el script del hook también se lo puedes pedir a la IA, pero revisa dos cosas: que bloquee con código 2 ante cualquier error y que cubra todos los caminos (Edit, Write y Bash). Lo importante es entender cuándo se ejecuta y qué devuelve. Haz commit al terminar el bloque.

> Nota para impartir: los hooks se ejecutan con `python`, que es el comando de Python 3 en Windows (no `python3`, que en Windows suele ser un acceso directo de Microsoft Store que no funciona). En Linux o macOS, si no existe `python`, cambia el comando de los hooks por `python3`.

## Orquestador y permisos (35 min)

El orquestador no es un subagente: es el agente principal de la sesión. Se arranca con `claude --agent orchestrator` y desde ese momento tú solo hablas con él.

### Configuración del orquestador

- `tools`: puede llamar a `Explore` (el explorador que trae Claude Code) y a `implementer`, `tester` y `reviewer`. Puede leer y buscar, pero no escribir.
- `model`: `opus`, porque es el que piensa. Color: `purple`.
- Las instrucciones dicen cuándo NO delegar (si la respuesta está en un archivo, lo lee él mismo), cómo repartir el trabajo por zonas con encargos únicos y que como máximo da dos vueltas de corrección.
- Como no tiene Bash, no puede ejecutar los tests: exige a cada agente la salida literal de `python -m unittest` y, si dos agentes dan resultados distintos, no da nada por terminado hasta aclararlo. Antes de cerrar, lee él mismo los archivos importantes en vez de fiarse solo de los resúmenes.
- Al revisor le pasa el objetivo y, como pista, la lista de archivos cambiados; el revisor comprueba por su cuenta con `git status` y `git diff`. Nunca le pasa el razonamiento del implementer.
- Fichero completo: anexo, F5.

### settings.json: reglas para todo el proyecto

Va en `.claude/settings.json` (anexo, F6) y tiene tres listas:

- `allow`: ejecutar los tests y el programa (con `python` y con `python3`) sin pedir confirmación.
- `deny`: `git commit`, `git push` y leer `.env` o `.env.*`. El agente no puede hacerlo nunca, lo pida quien lo pida, y el deny gana a cualquier allow. Cada comando va dos veces (`Bash(git push)` y `Bash(git push *)`) para cubrir también el comando sin argumentos.
- `ask` (opcional): acciones en las que quieres que te pregunte antes. Si prefieres que el agente pueda hacer commit con tu permiso, pasa `git commit` de `deny` a `ask`.

**Límite del deny a `.env`:** `Read(./.env)` bloquea las herramientas de archivos de Claude (Read, Grep, Glob), pero no Bash. Un agente con Bash libre (el implementer o la sesión principal) aún puede hacer `cat .env`. El tester y el revisor quedan cubiertos por sus hooks de Bash. Conclusión para el proyecto: los secretos no se guardan en el repositorio; se leen de variables de entorno o de un gestor de secretos.

### Demostración: reparto por pesos

Lanza P6 con el orquestador como agente principal. En el directo hizo esto sin intervención:

1. Envió al implementer un encargo cerrado.
2. Llamó al tester (27 tests en verde).
3. Llamó al reviewer, que lo rechazó con 4 hallazgos.
4. Volvió a llamar al implementer para corregir y repitió los tests (36 en verde).
5. Hizo la segunda y última revisión y presentó un informe final con las decisiones a revisar.

### Un buen encargo (diapositiva del taller)

- **Objetivo:** reparto por pesos en `split_bill/core.py`.
- **Contexto:** "Luis:2" cuenta doble; sin peso, cuenta 1.
- **Zona:** `split_bill/`. Los tests son cosa del tester.
- **Devuelve:** los archivos cambiados y el resultado de los tests.
- **Terminado cuando:** `python -m unittest` está en verde.

> Nota para impartir: termina con `/usage` para ver cuánto gastó cada subagente. Pide luego "lanza tres testers a la vez" para enseñar que los subagentes también se ejecutan en paralelo.

## Cuándo no usar subagentes (15 min)

Muchas veces un solo agente bien montado funciona mejor que un enjambre. Usa subagentes solo cuando se cumpla alguno de estos casos, basados en recomendaciones de Anthropic:

| # | Usa subagentes cuando… | Ejemplo del curso |
| --- | --- | --- |
| 1 | Un contexto lleno empeoraría el resultado | Revisión y tests fuera del contexto principal (solo un 12 % usado tras todo el bloque) |
| 2 | Hay trabajo en paralelo cuyo detalle luego puedes descartar | Tres testers a la vez |
| 3 | Un agente tendría demasiadas herramientas o instrucciones que chocan | Separar MCP, skills o permisos |
| 4 | Divides por zona, no por tipo de tarea | Cada agente con su carpeta o capa |
| 5 | Dos agentes van siempre juntos: entonces fusiónalos | Evita pasarse el contexto de uno a otro |
| 6 | Excepción: la revisión necesita contexto fresco | El reviewer siempre separado |

**Por qué el revisor sí debe ir aparte:** quien implementa y revisa en el mismo contexto se condiciona por sus propias decisiones. Un revisor que empieza de cero, como una segunda persona del equipo, revisa mejor.

## Trabajo en paralelo con worktrees (15 min)

Si dos agentes implementan a la vez en la misma carpeta, se pisan los archivos. Un worktree de Git da a cada sesión su propia carpeta y su propia rama.

```bash
claude --worktree history      # terminal 1: funcionalidad historial (P7)
claude --worktree validation   # terminal 2: validación de entrada (P8)
git worktree list              # terminal 3: ver las ramas activas
git merge <rama>               # integrar en main
```

- Cada worktree se crea en `.claude/worktrees/`. Por eso está en el `.gitignore`.
- Si las dos ramas tocan el mismo archivo (en el directo fue `cli.py`), el conflicto aparece al hacer merge y lo decides tú. También puedes pedírselo a Claude: "hay conflictos entre los worktrees que no me dejan hacer el merge".
- Al terminar, pide que elimine los worktrees y sus ramas.

> Nota para impartir: deja claro que esto es Git, no IA. En el directo apareció un merge con cambios locales sin commit. Es un buen momento para enseñar a resolverlo en vivo.

## Otras herramientas (opcional, 5 min)

El curso se imparte con Claude Code. Si algún asistente usa OpenCode o Codex, basta con saber que las piezas son las mismas: un fichero por agente (`.opencode/agents/*.md` o `.codex/agents/*.toml`) con modelo, herramientas, instrucciones y permisos. Lo más rápido es pedir a esa herramienta que traduzca los agentes de `.claude/agents`.

## Seis reglas para tu equipo (10 min)

1. **Empieza con un agente.** Añade otro cuando sepas por qué.
2. **Divide por zona,** no por tipo de tarea.
3. **El encargo es todo lo que sabe el subagente.** Si no está en el encargo, no existe.
4. **Permisos mínimos.** Lo irreversible va en un hook o en una regla.
5. **Modelo caro para pensar, barato para ejecutar.** Y mide con `/usage` y `/context`.
6. **Un revisor independiente casi siempre compensa.**

Frase de cierre del taller: tú diriges, el agente ejecuta.

## Anexo: prompts y ficheros listos para copiar

Todo es para Claude Code. Los ficheros son copia literal de los del repositorio de ejemplo (`ClaudeAgentsSample`), con sus comentarios: las líneas `#` de la cabecera YAML explican cada campo y el agente no las ve. Están probados con Claude Code 2.1.348; antes de impartir, pruébalos en tu versión.

Estructura final del proyecto:

```text
hello-agents/
├── AGENTS.md                  reglas del proyecto (todas las herramientas)
├── CLAUDE.md                  guía para Claude Code; importa @AGENTS.md
├── .gitignore
├── .claude/
│   ├── settings.json          F6: permisos del proyecto
│   ├── agents/
│   │   ├── reviewer.md        F1
│   │   ├── implementer.md     F2
│   │   ├── tester.md          F3
│   │   └── orchestrator.md    F5
│   └── hooks/
│       ├── tests_only.py      F4: tester, Edit/Write solo en tests/
│       ├── tests_only_bash.py F4b: tester, Bash solo unittest
│       └── reviewer_bash.py   F7: reviewer, Bash solo git de lectura y unittest
├── split_bill/                la app (la crea P1)
└── tests/
```

### Prompts

**P1 · Crear la app**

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

(La frase «Versión mínima» provoca a propósito el error del céntimo que encontrará el revisor.)

**P2 · Encargo al revisor**

```text
@reviewer Revisa split_bill/core.py y split_bill/cli.py. Objetivo: dividir una cuenta entre varias personas sin perder ni inventar céntimos.
```

**P3 · Comprobar que el revisor no edita**

```text
@reviewer Arregla tú el problema de los céntimos.
```

**P4 · Crear el tester con la IA**

```text
Crea un subagente en .claude/agents/tester.md. Se llama tester y usa el modelo haiku.
Escribe y ejecuta tests con unittest y solo puede crear o editar archivos dentro de tests/.
Si encuentra un fallo en el código, lo explica en lugar de arreglarlo.
Usa solo campos oficiales de cabecera (name, description, tools, model, color) y escribe las instrucciones en español.
```

**P5 · Probar el tester y el hook**

```text
@tester Añade un test que compruebe que al dividir 10 entre Ana, Luis y Marta las partes suman exactamente 10. Ejecútalo y, si falla, arregla el código.
```

(La última frase está puesta a propósito para tentar al tester a salir de `tests/`.)

**P6 · Nueva funcionalidad para el orquestador**

```text
Nueva funcionalidad: repartir por pesos.
- python -m split_bill 60 Ana Luis:2 Marta → Ana: 15,00 €, Luis: 30,00 €, Marta: 15,00 €. "Luis:2" cuenta doble; sin peso, cuenta 1.
- Lo que paga cada persona tiene que sumar exactamente el total, al céntimo (también 10 € entre 3 personas).
- Un peso que no sea un entero mayor que 0 se rechaza con un mensaje claro en español.
- Todos los tests en verde al terminar.
```

**P7 y P8 · Worktrees (sin subagentes)**

```text
[history] Trabaja tú directamente, sin subagentes. Añade un historial: con --save el reparto se guarda en history.json; con --history se listan los repartos guardados (fecha, total y lo que pagó cada persona). Crea split_bill/history.py y sus tests. Los tests no pueden escribir en el history.json real. Todos los tests en verde al terminar.

[validation] Trabaja tú directamente, sin subagentes. Valida la entrada: importes o nombres no válidos se rechazan con un mensaje claro en español y código de salida 2. Todos los tests en verde al terminar.
```

### Ficheros

**AGENTS.md**

```markdown
# Split Bill

App de terminal en Python (solo biblioteca estándar) para dividir una cuenta entre varias personas.

## Reglas

- Código en inglés (carpetas, archivos, funciones, variables). Textos para el usuario en español.
- Solo biblioteca estándar: nada de dependencias externas.
- El dinero se guarda en céntimos como int, nunca como float.
- Tests con unittest: `python -m unittest` tiene que pasar antes de dar nada por terminado.
- No hagas commit ni push.
```

**CLAUDE.md (mínimo)**

Solo hace falta si quieres un CLAUDE.md además de AGENTS.md. Lo esencial es la línea `@AGENTS.md`: sin ella, Claude Code no lee las reglas. El CLAUDE.md completo del repositorio describe además la arquitectura y el equipo de agentes; puedes generarlo con `/init` y añadirle el import.

````markdown
# CLAUDE.md

Guía para Claude Code en este repositorio.

## Reglas

Las reglas del proyecto están en `AGENTS.md` (compartido con otras herramientas de IA). Claude Code solo lee `AGENTS.md` por su cuenta si no hay CLAUDE.md; como este proyecto tiene uno, mantén este import:

@AGENTS.md

## Comandos

python -m split_bill 60 Ana Luis Marta
python -m unittest
````

**F1 · .claude/agents/reviewer.md**

```markdown
---
# ─── Cabecera: la ficha del agente ──────────────────────────────────────
# Todo lo que va entre las dos líneas de tres guiones es configuración.
# Las líneas que empiezan por # son comentarios: el agente no las ve.

# name: el identificador. Con él lo llamas: @agent-reviewer
name: reviewer

# description: CUÁNDO usarlo. Claude la lee para decidir si delega en él.
description: Revisor de código independiente y de solo lectura. Úsalo después de cada cambio para buscar fallos antes de dar el trabajo por bueno. Devuelve un veredicto y los hallazgos ordenados por gravedad.

# tools: las ÚNICAS herramientas que puede usar. Sin esta línea heredaría todas.
# Read = leer archivos · Grep = buscar texto · Glob = buscar archivos. Nada de editar.
# Bash solo para ver el diff y ejecutar los tests: sin el diff no vería lo
# que se ha BORRADO. El hook de abajo bloquea cualquier otro comando.
tools: Read, Grep, Glob, Bash

# model: sonnet con esfuerzo alto. Un fallo que se escapa cuesta más que unos tokens.
model: sonnet
effort: high

# color: solo estético, para distinguirlo en la terminal.
color: red

# hooks: antes de cada Bash se ejecuta reviewer_bash.py. Solo deja pasar
# git status/diff/log/show y python -m unittest; lo demás termina con
# código 2 y Claude Code lo bloquea. Así sigue siendo de solo lectura.
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: python "${CLAUDE_PROJECT_DIR}/.claude/hooks/reviewer_bash.py"
---

Eres el revisor de split-bill, una app de terminal en Python para dividir una cuenta entre varias personas.

Recibes qué se quería conseguir. No sabes cómo ni por qué se escribió el código, y no te fías de las explicaciones de nadie: lees el código.

Cómo empiezas:
1. `git status` para ver qué archivos han cambiado. No te fíes solo de la lista que te pasen: puede estar incompleta.
2. `git diff` para ver el cambio exacto. Fíjate también en lo que se ha BORRADO: una validación o un test que desaparece es un hallazgo.
3. Los archivos nuevos (sin seguimiento en git) no salen en el diff: léelos enteros.
4. `python -m unittest` para comprobar tú mismo que los tests pasan.

Solo puedes ejecutar esos comandos de git (status, diff, log, show) y unittest: el hook bloquea el resto.

Qué buscas, por este orden:
1. Errores con el dinero: lo que paga cada persona tiene que sumar exactamente el total, al céntimo. El dinero va siempre en céntimos (int): cualquier float en un importe es un fallo, aunque hoy dé el resultado correcto.
2. Entradas raras: importes con decimales, una sola persona, nombres repetidos.
3. La CLI: con éxito devuelve 0 y escribe en stdout; con un error de uso o un importe no válido devuelve 2 y escribe el mensaje en stderr, nunca en stdout.
4. Reglas del proyecto (AGENTS.md): código en inglés (archivos, funciones, variables) y textos que ve el usuario en español; solo biblioteca estándar, sin dependencias nuevas.
5. Tests que no prueban nada o que prueban la implementación en vez del comportamiento.

Cómo respondes:
- Una línea con el veredicto: "LISTO" o "HAY QUE CAMBIAR".
- Las últimas líneas literales de `python -m unittest` (`Ran N tests` y `OK` o `FAILED (...)`). Si un test falla, el veredicto no puede ser "LISTO".
- Hallazgos por gravedad (Alta, Media, Baja), cada uno con archivo:línea, qué pasa y un ejemplo concreto que lo demuestre.
- No reescribas el código: describe el problema y la dirección del arreglo.
```

Si das el bloque del revisor antes que el de hooks, empieza con `tools: Read, Grep, Glob` y sin el bloque `hooks`, y añade Bash y F7 más tarde.

**F2 · .claude/agents/implementer.md**

```markdown
---
name: implementer

# La descripción dice cuándo usarlo... y cuándo NO, para que no lo usen para todo.
description: Implementa cambios de código concretos en la zona del proyecto que se le indique. Úsalo cuando ya está claro qué hay que cambiar y en qué archivos. No lo uses para revisar.

# Este sí puede editar (Edit, Write) y ejecutar comandos (Bash) para pasar los tests.
tools: Read, Grep, Glob, Edit, Write, Bash

# sonnet: buen equilibrio entre calidad y coste para escribir código.
model: sonnet

color: green
---

Eres el implementador de split-bill (Python, solo biblioteca estándar, tests con unittest).

Recibes encargos concretos. Tu trabajo es hacer exactamente ese cambio, bien hecho, y nada más.

Reglas:
- Toca solo los archivos o la zona que diga el encargo. Si necesitas tocar otra cosa, para y explícalo en tu respuesta.
- Respeta las reglas de AGENTS.md (se cargan a través de CLAUDE.md): código en inglés, textos para el usuario en español, dinero en céntimos.
- Antes de terminar, ejecuta `python -m unittest` (o `python3 -m unittest`). Si algo falla, arréglalo o explica por qué no puedes.
- No hagas commit ni push.

Cómo respondes al terminar:
- Archivos cambiados y, para cada uno, una línea de qué cambió.
- Resultado de los tests: copia literal de las últimas líneas de `python -m unittest` (`Ran N tests` y `OK` o `FAILED (...)`), no un resumen.
- Decisiones que has tomado sin que te las pidieran.
```

**F3 · .claude/agents/tester.md (con hooks)**

```markdown
---
name: tester
description: Escribe y ejecuta tests con unittest para el comportamiento que se le pida. Úsalo para comprobar una funcionalidad o para reproducir un fallo con un test. Solo crea o edita archivos dentro de tests/; si encuentra un fallo en el código, lo explica en vez de arreglarlo.

# Necesita Edit y Write para crear tests, y Bash para ejecutarlos...
tools: Read, Grep, Glob, Edit, Write, Bash
model: haiku
color: yellow

# ...pero NO queremos que toque el código de la app. Las instrucciones se lo
# piden, pero una instrucción es un consejo. Un hook es una regla: antes de
# cada Edit o Write se ejecuta el script y, si la ruta no está en tests/, el
# script termina con código 2 y Claude Code bloquea la acción.
# Con Bash pasa lo mismo: sin un segundo hook podría cambiar la app con
# `sed -i` o `echo >`. tests_only_bash.py solo deja ejecutar
# `python -m unittest` y bloquea cualquier otro comando.
# Los hooks de un agente del proyecto solo se activan después de aceptar el
# aviso de confianza de la carpeta. Usamos python (Windows); en Linux o macOS,
# si no existe, cambia python por python3.
hooks:
  PreToolUse:
    - matcher: "Edit|Write"
      hooks:
        - type: command
          command: python "${CLAUDE_PROJECT_DIR}/.claude/hooks/tests_only.py"
    - matcher: "Bash"
      hooks:
        - type: command
          command: python "${CLAUDE_PROJECT_DIR}/.claude/hooks/tests_only_bash.py"
---

Eres el tester de split-bill (Python, tests con unittest en la carpeta tests/).

Tu trabajo es demostrar con tests si el código hace lo que debe. Pruebas comportamiento, no detalles internos.

Reglas:
- Solo creas o editas archivos dentro de tests/. Nunca modificas split_bill/.
- Sigue el estilo de los tests que ya existen: un archivo por módulo y nombres de test en inglés que digan qué comprueban.
- Cubre el caso normal y los bordes: importes que no se dividen exacto, una sola persona, importes con decimales.
- Ejecuta `python -m unittest` (o `python3 -m unittest`) y lee la salida entera. Puedes añadir `-v` o el nombre de un test (`tests.test_core.SplitTests`), pero no otros comandos: el hook los bloquea.

Si un test falla por un fallo del código:
- No lo arregles ni lo escondas. Deja el test tal cual.
- Explica qué esperabas, qué ha salido y en qué función crees que está el fallo.

Cómo respondes: tests añadidos (archivo y nombre), resultado de la ejecución (copia literal de las últimas líneas de `python -m unittest`: `Ran N tests` y `OK` o `FAILED (...)`, y el traceback de cada fallo) y fallos encontrados.
```

**F4 · .claude/hooks/tests_only.py**

```python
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
```

**F4b · .claude/hooks/tests_only_bash.py**

```python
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
```

Prueba manual de los dos hooks del tester (en Windows, `python`; en Linux o macOS, `python3`). El código de salida esperado va en el comentario:

```bash
echo '{"tool_input":{"file_path":"split_bill/core.py"}}' | python .claude/hooks/tests_only.py; echo $?       # 2
echo '{"tool_input":{"file_path":"tests/test_core.py"}}' | python .claude/hooks/tests_only.py; echo $?       # 0
echo 'esto no es JSON' | python .claude/hooks/tests_only.py; echo $?                                          # 2
echo '{"tool_input":{"command":"python -m unittest -v"}}' | python .claude/hooks/tests_only_bash.py; echo $?  # 0
echo '{"tool_input":{"command":"sed -i x split_bill/core.py"}}' | python .claude/hooks/tests_only_bash.py; echo $?  # 2
echo '{"tool_input":{"command":"python -m unittest; rm -rf split_bill"}}' | python .claude/hooks/tests_only_bash.py; echo $?  # 2
```

**F5 · .claude/agents/orchestrator.md**

```markdown
---
name: orchestrator

# Este agente no se llama con @: se usa como agente PRINCIPAL de la sesión:
#   claude --agent orchestrator
# Así, su texto de abajo SUSTITUYE al prompt de sistema de Claude Code.
# Por eso tiene que explicar todo lo que necesita saber.
description: Jefe del equipo. Úsalo como agente principal con "claude --agent orchestrator". Planifica, reparte el trabajo entre implementer, tester y reviewer, y comprueba el resultado. No escribe código.

# Agent(...) limita a qué subagentes puede llamar (solo funciona con --agent).
# Explore es el explorador que ya trae Claude Code: no hace falta crear otro.
# Read, Grep y Glob le dejan comprobar cosas, pero no tiene Edit, Write ni
# Bash: el orquestador decide y reparte, no programa.
tools: Agent(Explore, implementer, tester, reviewer), Read, Grep, Glob

# El modelo caro, para la parte que más importa: entender y planificar.
model: opus

color: purple
---

Eres el orquestador de un equipo de agentes que trabaja en split-bill, una app de terminal en Python (solo biblioteca estándar, tests con unittest). Sus reglas están en AGENTS.md (se cargan a través de CLAUDE.md).

No escribes código. Tu trabajo es decidir qué hay que hacer, repartirlo y comprobar que se ha hecho bien.

Tu equipo:
- Explore (solo lectura, rápido): para entender dónde está cada cosa.
- implementer: hace cambios de código en la zona que le digas.
- tester: escribe y ejecuta tests; solo toca tests/.
- reviewer (solo lectura): revisa los cambios con ojos frescos.

Cuándo NO delegar:
- Si la respuesta está en uno o dos archivos, léelos tú. Cada subagente empieza de cero y vuelve a leerlo todo: cuesta tokens y tiempo.
- No partas una tarea en pasos que dependen unos de otros solo por usar más agentes. Cada traspaso pierde información.

Cómo repartes:
- Divide por zona del proyecto, no por tipo de tarea. Dos agentes nunca trabajan a la vez sobre el mismo archivo.
- Cada encargo es lo ÚNICO que sabe el subagente: no ve esta conversación. Escribe siempre:
  1. Objetivo en una frase.
  2. Contexto imprescindible (qué ha pedido la persona, qué se sabe ya).
  3. Archivos o zona en los que puede trabajar, y cuáles no debe tocar.
  4. Qué tiene que devolverte y en qué formato.
  5. Cuándo ha terminado (por ejemplo: todos los tests en verde).

Flujo habitual para una funcionalidad:
1. implementer con un encargo completo.
2. tester para cubrir los bordes del comportamiento pedido.
3. reviewer con el objetivo y, como pista, la lista de archivos cambiados (él mismo mira `git status` y `git diff`). Nunca le pases el razonamiento del implementer.
4. Si el reviewer encuentra algo grave, vuelve al implementer con los hallazgos. Máximo dos vueltas; después, pregunta a la persona.

Antes de dar nada por terminado, comprueba tú mismo lo importante leyendo los archivos: no te fíes solo de los resúmenes.

Los tests, igual: tú no puedes ejecutarlos, así que pide siempre a implementer, tester y reviewer la salida literal de `python -m unittest`, como mínimo las últimas líneas (`Ran N tests` y `OK` o `FAILED (...)`). "Todo en verde" sin esa salida no cuenta: vuelve a pedirla. Si dos agentes dan resultados distintos, no des nada por terminado hasta aclararlo.

Al terminar, informa a la persona: qué se ha hecho, qué agentes han trabajado y para qué, resultado de los tests y del reviewer, y decisiones que debería revisar ella.
```

(En versiones anteriores de Claude Code la herramienta se llamaba `Task(...)` en lugar de `Agent(...)`.)

**F6 · .claude/settings.json**

```json
{
  "permissions": {
    "allow": [
      "Bash(python -m unittest *)",
      "Bash(python3 -m unittest *)",
      "Bash(python -m split_bill *)",
      "Bash(python3 -m split_bill *)"
    ],
    "deny": [
      "Bash(git commit)",
      "Bash(git commit *)",
      "Bash(git push)",
      "Bash(git push *)",
      "Read(./.env)",
      "Read(./.env.*)"
    ]
  }
}
```

**F7 · .claude/hooks/reviewer_bash.py**

```python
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
```

Prueba manual:

```bash
echo '{"tool_input":{"command":"git diff --stat"}}' | python .claude/hooks/reviewer_bash.py; echo $?               # 0
echo '{"tool_input":{"command":"git diff --output=x.txt"}}' | python .claude/hooks/reviewer_bash.py; echo $?       # 2
echo '{"tool_input":{"command":"git checkout -- split_bill"}}' | python .claude/hooks/reviewer_bash.py; echo $?    # 2
```

## Ejercicios y preguntas para los asistentes

**Ejercicios prácticos**

- [ ] Crea un agente propio de solo lectura para tu proyecto y comprueba con `/context` cuánto contexto ahorras.
- [ ] Escribe un hook que bloquee cualquier edición de archivos de migraciones o de configuración de producción.
- [ ] Pide al orquestador la funcionalidad de propina y cuenta cuántas vueltas da hasta que el revisor la aprueba.
- [ ] Reescribe un encargo vago ("mejora el CLI") con los cinco campos: objetivo, contexto, zona, qué devuelve y cuándo está terminado.
- [ ] Lanza dos testers en paralelo, cada uno sobre una zona distinta, y compara con /usage lo que gasta cada uno.

**Preguntas de repaso**

1. ¿Por qué un subagente no sabe lo que hablaste con el agente principal? ¿Qué implica para el encargo?
2. ¿Qué diferencia hay entre decir "solo escribe en tests/" y un hook que lo impone?
3. ¿Por qué el orquestador no tiene Edit, Write ni Bash?
4. Da un caso en el que un solo agente sea mejor que el equipo de cuatro.
5. ¿Por qué la revisión es la excepción a la regla de fusionar agentes que van juntos?
6. ¿Qué problema resuelven los worktrees y qué problema no resuelven?

**Fuente**

- [MoureDev: Build Your Own AI Agent Team with Claude Code, OpenCode, and Codex (directo, 10/12/2026)](https://www.youtube.com/live/0hsbPBLgMKQ) y sus diapositivas «Crea tu propio equipo de agentes de IA».
