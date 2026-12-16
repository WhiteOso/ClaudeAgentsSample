# Split Bill: ejemplo de equipo de agentes con Claude Code

Este repositorio tiene dos partes:

1. **Split Bill:** una app de terminal en Python que reparte una cuenta entre varias personas. Es pequeña a propósito, para que la atención esté en los agentes.
2. **Un equipo de cuatro agentes de Claude Code** (orquestador, implementador, tester y revisor) en `.claude/agents/`, con hooks y permisos que limitan lo que puede hacer cada uno.

Sirve como ejemplo para aprender a crear y usar subagentes. Las guías de `Docs/` explican paso a paso cómo se construyó.

## Requisitos

- Python 3 (solo biblioteca estándar, sin dependencias). Probado con Python 3.14.6 en Windows. «Python 3» es la versión, no el nombre del comando: ver [Python en Windows](#python-en-windows).
- Git.
- [Claude Code](https://code.claude.com/docs) para usar el equipo de agentes. Probado con la versión 2.1.348.

## La app

```bash
python -m split_bill 60 Ana Luis Marta
```

```text
Ana: 20,00 €
Luis: 20,00 €
Marta: 20,00 €
```

- El importe admite `,` o `.` como separador decimal, con dos decimales como máximo (`12,50`, `12.5`).
- El dinero se calcula en céntimos (enteros), nunca con `float`. Si el total no se divide exacto, los céntimos que sobran van uno a uno a las primeras personas de la lista, así que lo que paga cada persona suma exactamente el total: 10 € entre tres son 3,34 + 3,33 + 3,33.
- Se rechazan los importes no válidos o negativos y los nombres repetidos. En ese caso, el mensaje de error sale por stderr y el código de salida es 2.

Tests:

```bash
python -m unittest
```

En Windows, si el € sale como `�`, es la codificación de la consola: ejecuta `$env:PYTHONUTF8=1` (PowerShell) o `set PYTHONUTF8=1` (cmd) antes.

### Python en Windows

Todos los comandos de este repositorio usan `python`, porque así se llama Python 3 en Windows.

| Sistema | Comando | Comprobación |
| --- | --- | --- |
| Windows | `python` (o el lanzador `py`) | `python --version` → `Python 3.14.6` |
| Linux / macOS | normalmente `python3` | `python3 --version` |

- En Windows **no uses `python3`**. Aunque el comando exista, suele ser un acceso directo de Microsoft Store que no ejecuta Python y responde «no se encontró Python; ejecutar sin argumentos para instalar desde el Microsoft Store…». Puedes desactivarlo en Configuración → Aplicaciones → Configuración avanzada de aplicaciones → Alias de ejecución de aplicaciones.
- En Linux o macOS, donde a menudo solo existe `python3`, cambia `python` por `python3` en los comandos y en los hooks de `.claude/agents/tester.md` y `.claude/agents/reviewer.md`. Los permisos de `.claude/settings.json` y los hooks ya aceptan las dos formas.

## El equipo de agentes

| Agente | Modelo | Herramientas | Para qué |
| --- | --- | --- | --- |
| `orchestrator` | opus | `Agent`, Read, Grep, Glob | Agente principal. Planifica, reparte el trabajo y comprueba el resultado. No escribe código. |
| `implementer` | sonnet | Read, Grep, Glob, Edit, Write, Bash | Hace los cambios de código en la zona que le indiquen y ejecuta los tests. |
| `tester` | haiku | Read, Grep, Glob, Edit, Write, Bash | Escribe y ejecuta tests. Los hooks solo le dejan escribir en `tests/` y ejecutar `python -m unittest`. |
| `reviewer` | sonnet (esfuerzo alto) | Read, Grep, Glob, Bash | Revisa los cambios con contexto limpio. Su hook solo le deja usar `git status/diff/log/show` y `python -m unittest`. |

Para trabajar con el equipo, arranca Claude Code con el orquestador como agente principal:

```bash
claude --agent orchestrator
```

También puedes llamar a un agente concreto desde una sesión normal con `@reviewer`, `@tester`, etc.

> **Importante:** la primera vez que abras Claude Code en esta carpeta, acepta el aviso de confianza. Sin él, Claude Code se salta en silencio los hooks de los agentes: el tester y el revisor funcionan, pero sin sus restricciones. No basta con haber confiado en una carpeta padre, y en `claude -p` estos hooks no se ejecutan nunca.

El revisor compara contra el último commit (`git diff`), así que haz commit antes de cada tarea nueva para que vea solo lo que ha cambiado.

## Estructura

```text
.
├── AGENTS.md                  Reglas del proyecto, compartidas con otras herramientas de IA
├── CLAUDE.md                  Guía para Claude Code (en inglés); importa AGENTS.md
├── .claude/
│   ├── settings.json          Permisos: deja ejecutar tests y app; prohíbe commit, push y leer .env
│   ├── agents/                Los cuatro agentes (prompts en español)
│   └── hooks/                 Scripts que imponen los límites del tester y del revisor
├── split_bill/
│   ├── core.py                Lógica: parse_amount, split, format_euros
│   ├── cli.py                 Línea de comandos
│   └── __main__.py            Punto de entrada de python -m split_bill
├── tests/                     Tests con unittest (uno por módulo)
└── Docs/                      Guías del curso y prompt original
```

### AGENTS.md y CLAUDE.md

`AGENTS.md` tiene las reglas del proyecto en un formato que leen varias herramientas de IA. Claude Code solo lo lee por su cuenta cuando no hay `CLAUDE.md`; como aquí hay uno, `CLAUDE.md` lo importa con la línea `@AGENTS.md`. Las reglas se editan en `AGENTS.md`.

### Reglas del proyecto

- Código en inglés y textos para el usuario en español.
- Solo biblioteca estándar.
- Dinero en céntimos (`int`), nunca `float`.
- `python -m unittest` tiene que pasar antes de dar algo por terminado.
- Los agentes no hacen commit ni push: lo haces tú.

## Guías

- [Guía del curso: crea tu equipo de agentes de IA](Docs/Gu%C3%ADa%20del%20curso%20crea%20tu%20equipo%20de%20agentes%20de%20IA.md): conceptos, cuándo usar (y cuándo no) subagentes, y todos los ficheros listos para copiar.
- [Guía express](Docs/Gu%C3%ADa%20express%20equipo%20de%20agentes%20con%20Claude%20Code.md): chuleta paso a paso, con lo que debería pasar en cada paso.
- [Prompt original](Docs/0_prompt_original.txt) con el que se creó la app.

## Licencia

[MIT](LICENSE).
