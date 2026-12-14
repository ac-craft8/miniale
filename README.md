# miniale

[Leer en español](README.es.md)

miniale is a free add-on (a "plugin", MIT license) for **Claude Code**, Anthropic's AI that works on the files of your
computer. It is meant for people who are building something and may not know how to program. It changes how Claude
talks to you and how it handles your files. It was born from the working rules of ac.

Status: **v0.5.0** (2026-12-14). What changed and why: `CHANGELOG.md`; design: `docs/DESIGN.md`; data:
`docs/evidencia.md` (the last three are in Spanish).

## What you will notice
- **Short, plain answers in your language.** Write in English and it answers in English; write in Spanish and it
  answers in Spanish.
- **It asks before building something new.** Say "make me…" and it asks one or two easy questions with choices;
  answer with the letter and it builds. Say "just do it" to skip the questions.
- **Small fixes and changes it just does**, without asking.
- **Ideas and questions are not orders.** It writes a passing idea down, or answers, without touching your files.
- **Look, don't touch.** Say "don't edit" or "evaluate" and it only reads, until you say "apply".
- **One question at a time**, with choices a) b) that you can answer with a letter.
- **No codes.** No rule numbers or save-point numbers unless you ask; if something failed it says so in plain words
  ("not tested yet").
- **A trail of what changed.** It writes a list of changes (`CHANGELOG.md`) and saves "commits" (save points on your
  computer). It is told not to send them anywhere unless you ask.
- **Safety checks before each save point.** It stops one that carries passwords, keys or `.env` files (where secrets
  usually live), one signed as written by an AI, and one with code but no entry in the list of changes.
- **Long jobs run in the background**, so you can keep chatting; it is told to say first what they will cost.

## What it does not do
- It does not put your app on the internet. It works with files on your computer.
- It has no memory of its own. What Claude remembers from one conversation to the next is Claude Code's memory.
- It is not a guarantee. Most of it is written instructions that the AI can miss, so check what it gives you. The
  safety checks are small programs that look for common cases; if one breaks, it lets the action through.

## What you need
- **Claude Code v2.1.292 or newer, with a paid plan** (or paid API credits). miniale is free; Claude Code is not. How to
  install it: <https://code.claude.com/docs/en/overview>.
- **git and Python 3** installed on your computer (git saves the history; the safety checks run on Python).
- The automated tests run on Linux.

## Install
Open a terminal (the window where you type commands) and paste this one command:
```
claude plugin install miniale --marketplace ac-craft8/miniale --scope user
```
Then start a new session: type `claude` inside the folder of your project. The two helper plugins it needs
(superpowers and caveman) install by themselves. Tried on 2026-12-11 on an empty setup with no GitHub SSH key: about
5 seconds.

With an older Claude Code, in two steps:
```
claude plugin marketplace add ac-craft8/miniale
claude plugin install miniale@ac-lab --scope user
```
If you already had superpowers from another marketplace, keep only one (for example
`claude plugin uninstall superpowers@superpowers-dev`).

## Try it
1. Type: `make me a small web page with a button that counts clicks`
2. It asks you an easy question with choices.
3. Answer with the letter. It builds it and tells you where to open it.

| You write | What it does |
| :- | :- |
| "make me…" (something new) | asks one or two easy questions, then builds |
| "just do it" | builds right away |
| "change…", "fix…" (something small) | does it right away |
| "evaluate", "don't edit" | looks and answers, changes nothing |
| "apply", "go ahead" | does what it proposed and saves it |
| "it doesn't work" | looks for the cause; fixes it if small, asks first if big or unsure |
| "it would be nice to…" (in the middle of a job) | writes the idea down in `todo.md` for later |

## Update, turn off, remove
```
claude plugin marketplace update ac-lab
claude plugin update miniale@ac-lab
```
Then type `/reload-plugins` in an open session, or start a new one. To turn it off: `claude plugin disable
miniale@ac-lab`. To remove it: `claude plugin uninstall miniale@ac-lab` (superpowers and caveman may stay; remove them
the same way).

## For developers

### What is inside
- **Output style** `plugins/miniale/output-styles/ac.md`: the language rule and the 11 working rules (written in
  Spanish). It applies when the plugin is on (`force-for-plugin`), goes in the system prompt (~1,100 tokens, cached)
  and keeps the coding instructions.
- **Skills** (the model picks them by their description, with the phrases people use, in English and Spanish): `cambio`
  (change: "make me…", "apply"), `bug` ("it doesn't work"), `evaluar` ("evaluate"), `idea` ("I'd like"), `modo` (read-only / free)
  and `gold-rules` (before editing).
- **Guards** (PreToolUse hooks, Python standard library only, fail open, 5 s at most; messages in Spanish and English):
  - read-only: after "don't edit" or "evaluate" it denies edits and commands that change files, until "apply" (it
    depends on the model loading the `modo` skill: the hook does not read your message);
  - commit: denies a commit signed by an AI, and one with code but no CHANGELOG.md (way out: `[skip-changelog]`);
  - secrets: denies a commit that carries keys, passwords or `.env` files (only what the commit would take; the value
    is never shown; way out: `miniale:permitir` on that line, with the user's OK);
  - each mode change, denial or error goes to `~/.claude/plugins/data/miniale-ac-lab/registro.jsonl` (no commands or
    messages; 256 KB cap) to count how often they stop something.
- **Background agents**: `investigador` (haiku, read-only, web), `obrero` (sonnet, makes approved changes) and
  `revisor` (sonnet, reviews a diff). If they get stuck they end with a question and the main session passes it to you.
- **Dependencies** (pinned by sha in `.claude-plugin/marketplace.json`): `superpowers` v7.0.2 and `caveman` (folder
  `plugins/caveman`). caveman (compressed answers) is off unless you ask: type `/caveman:caveman`; "stop caveman" turns
  it off. Never `ultracave` nor `megacave`: they break plain language.

### Try without installing
```
claude --plugin-dir ./plugins/miniale
```

### Tests
```
for t in plugins/miniale/scripts/test_*.py; do python3 "$t"; done
claude plugin validate . --strict && claude plugin validate plugins/miniale --strict
```
GitHub Actions runs the same on each push (`.github/workflows/validate.yml`).

### Evals (they cost money: they call the model)
Six cases in `plugins/miniale/evals/` (corto-es, gold-rules-antes-de-editar, pregunta-antes, no-edites, delega-fondo,
trivial-sin-brainstorm), all with Spanish prompts; there is no English case yet. Each run compares with and without the
plugin. One grader measures one rule (corto-es: conclusion-primero, siglas-explicadas, sin-titulos, en-espanol,
max-100-palabras), so you see which one fails. siglas-explicadas does not ask to explain the words of the question
(hub, switch, USB) nor household acronyms (Wi-Fi). Bash needs `bubblewrap` and `socat` on Linux. Run them with the
script, not with plain `claude plugin eval`, which loads only the plugin under test: without superpowers and caveman,
miniale does not load (both columns come out the same).
```
python3 plugins/miniale/scripts/evals.py --allow-tools Write Edit Bash --runs 3 --max-cost-usd 5
```
The script copies miniale to a temp folder with superpowers and caveman as installed
(`~/.claude/plugins/installed_plugins.json`), loads the three in each case, adds `--scaffold` (pregunta-antes creates a
test build folder), `--trust-plugin` and `--no-publish`, and leaves the result in `plugins/miniale/evals/results/<time>/`
with a start and end line in `evals/results/registro.jsonl`. One case: `--case no-edites`. Without the run with no
plugin (half the cost): `--ablation none`.

### Map
- `plugins/miniale/` the plugin: `output-styles/`, `skills/`, `agents/`, `hooks/`, `scripts/` (guards and tests),
  `knowledge/gold-rules/`, `evals/`
- `docs/DESIGN.md` design and decisions · `docs/evidencia.md` the numbers
- `LICENSE` MIT license · `CHANGELOG.md` one entry per change, always · `todo.md` ac's ideas and to-dos
