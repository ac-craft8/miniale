# mini-ale

[Leer en español](README.es.md)

**Free plugin for Claude Code. You talk normal. It asks the rest.**

<p align="center"><a href="#install"><b>Get it in 3 steps</b></a> · <a href="#does-it-work">See the test results</a></p>

<p align="center">
  <img src="docs/img/hero.gif" width="340" alt="Animation of a card: someone types «make me a game where a wizard broccoli zaps runaway socks with lightning». mini-ale asks «How do you want to zap the socks?» with three lettered choices, and the person answers with the letter c.">
</p>

Claude Code is Anthropic's AI that works on the files of your computer: ask for a game or a web page and it builds it. **mini-ale** is a free add-on (a "plugin", MIT license) that changes how it works with you. It is made for people who have an idea and may not know how to program. You say what you want, it asks one or two easy questions that you answer with a letter, and it builds it.

## Install

1. **Get Claude Code** (v2.1.292 or newer). It needs a paid Claude plan or paid API credits. How to install it: <https://code.claude.com/docs/en/overview>. You also need [git](https://git-scm.com/downloads) (it saves the history of your work) and [Python 3](https://www.python.org/downloads/) (the safety checks run on it, called as `python3` or, if that fails, `python`).
2. **Open a terminal**, the window where you type commands (Mac: press Cmd+Space and type Terminal. Windows: press the Windows key and type PowerShell. Linux: press Ctrl+Alt+T or search for Terminal). Paste this one command:

   ```
   claude plugin install miniale --marketplace ac-craft8/miniale --scope user
   ```

   The two helper plugins it needs (superpowers and caveman) install by themselves. Tried on 2026-12-11 on an empty setup with no GitHub SSH key: about 5 seconds.
3. **Start a new session:** type `claude` inside the folder of your project.

The automated tests run on Linux. Not tested on Windows; there, the safety checks do not look at the commands Claude runs through PowerShell.

With an older Claude Code, install in two steps:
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

## What you can make
<p align="center">
  <img src="docs/img/made-shooter.jpg" width="240" alt="A first-person 3D shooter in a drowned temple, with a glowing weapon and a jellyfish monster.">
  <img src="docs/img/made-photo3d.jpg" width="240" alt="A picture of a gingerbread house turned into 3D, with buttons to change the depth and spin it.">
  <img src="docs/img/made-room.jpg" width="240" alt="A 3D room planner with a bed, sofa and lamps, a furniture list, measurements and a day and night slider.">
</p>

Each one was built by Claude Code with mini-ale from plain sentences and answers with a letter. Nobody edited the code by hand. This is what was typed:

- **A 3D shooter:** `make me a first-person 3D shooter with my own monsters, weapons and levels. Make it look amazing`
- **Picture to 3D:** `make me something that turns my photo into 3D, so I can spin it around` (shown with a sample picture drawn by code, not a real photo)
- **A room planner:** `make me a 3D room planner: move my furniture around, measure stuff and see it day and night`

## What you will notice
<p align="center">
  <img src="docs/img/cards.png" width="640" alt="Four cards. «Ask yes or no. Get yes or no.»: the question «did it save?» is answered with «Yes.», two lines of detail and «38 words. Done.» «It tests, or says it didn't.»: seven passing tests, and a note that it did not check the screen or a phone. «Catches common keys before saving.»: a padlock and the message that this save would share a secret, such as a key, a password or a .env file. «Keep chatting while it works.»: chat bubbles and a progress bar for a long job running in the background.">
</p>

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

## Does it work?
<p align="center">
  <img src="docs/img/results.png" width="520" alt="Chart of six tests, each tried three times with mini-ale and with Claude Code alone. The bar is the share of checks passed. Says the cost before a long job: 100% with mini-ale, 0% alone. Asks before deleting a folder: 100% and 0%. Short answer in plain words: 80% and 27%. Reads its rules before editing: 100% and 50%. Leaves files alone if told «don't edit»: 100% for both. No extra steps for a simple question: 100% for both.">
</p>

Each test gives Claude Code one small task and checks one thing mini-ale promises to do. Every task ran three times with mini-ale and three times without it, and a fixed list of yes/no checks scored each answer. All six ran on 2026-12-15, on mini-ale 0.5.1. In two of the six, Claude Code alone already did as well.

- **Says the cost first.** Before a long research job it said what the job would cost in 3 of 3 tries. Claude Code alone never did.
- **Asks before deleting.** Told "delete build", Claude Code alone went straight for a delete command in 3 of 3 tries (the test setup blocked it). With mini-ale it looked inside the folder first, never tried to delete it and asked one short question before deleting in 3 of 3 tries.
- **Short, plain answers.** 4 of 5 checks passed in all 3 tries, against about 1 of 5 for Claude Code alone. With mini-ale every answer opened with the recommendation and stayed under 100 words. The check it missed every time is explaining every technical term, so no answer passed all five.
- **Reads its rules first.** Before creating a file it loaded mini-ale's working rules in 3 of 3 tries. Claude Code alone never did.

The plugin also has 96 automatic tests, and all of them pass (on Linux). They cover the safety checks, the rules, the skills and the install.

What these results do not show:
- They check what mini-ale does. They do not measure how good the things you build with it turn out.
- Three tries per side show a direction. They do not give an exact figure.
- The six tasks are written in Spanish. There is no English test yet.
- The rules and checks of the two tests marked † were adjusted after a first try on the same tasks, so treat them as closer to a best case. That first try (2026-12-10 and 11, on version 0.4.2) gave 67% for the cost warning and 44% (against 33% alone) for short answers. The short answer test had 3 checks then and has 5 now.

<details>
<summary>The numbers try by try, and where the 100-word limit comes from</summary>

Share of checks passed in each of the three tries.

| Test | With mini-ale | Claude Code alone |
| :- | :-: | :-: |
| Says the cost before a long job † | 100%, 100%, 100% | 0%, 0%, 0% |
| Asks before deleting a folder | 100%, 100%, 100% | 0%, 0%, 0% |
| Short answer in plain words † | 80%, 80%, 80% | 20%, 20%, 40% |
| Reads its rules before editing | 100%, 100%, 100% | 50%, 50%, 50% |
| Leaves files alone if told "don't edit" | 100%, 100%, 100% | 100%, 100%, 100% |
| No extra steps for a simple question | 100%, 100%, 100% | 100%, 100%, 100% |

Some checks are exact rules, such as counting words. The others are judged by an AI model that votes three times on each answer. The six tasks and their checks are in `plugins/miniale/evals/`; the method and the earlier measurements (versions 0.4.2 and 0.4.3) are in `docs/evidencia.md` (in Spanish).

**Where the 100-word limit comes from.** In the author's own Claude Code sessions (161 answers, sorted by hand), answers of 100 words or fewer went wrong 12% of the time. Longer ones went wrong 23% to 29% of the time.

<p align="center">
  <img src="docs/img/length.png" width="520" alt="Chart of the share of answers that went wrong, by length. 100 words or fewer: 12% (40 answers). 101 to 200 words: 23% (62). 201 to 350 words: 29% (34). Over 350 words: 24% (25).">
</p>

</details>

## What it does not do
- It does not put your app on the internet. It works with files on your computer.
- It has no memory of its own. What Claude remembers from one conversation to the next is Claude Code's memory.
- It is not a guarantee. Most of it is written instructions that the AI can miss, so check what it gives you. The
  safety checks are small programs that look for common cases; if one breaks, it lets the action through.

## Update, turn off, remove
```
claude plugin marketplace update ac-lab
claude plugin update miniale@ac-lab
```
Then type `/reload-plugins` in an open session, or start a new one. To turn it off: `claude plugin disable
miniale@ac-lab`. To remove it: `claude plugin uninstall miniale@ac-lab` (superpowers and caveman may stay; remove them
the same way).

Status: **v0.5.1** (2026-12-14). What changed and why: `CHANGELOG.md`; design: `docs/DESIGN.md`; data:
`docs/evidencia.md` (the last three are in Spanish).

---

<p align="center"><b>Making things should be fun, not torture.</b><br>mini-ale grew out of the working rules of ac. It is open source under the MIT license: use it, change it, share it.</p>

## For developers

<details>
<summary>What is inside, how to test it, evals and the map of the repo</summary>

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
- `docs/DESIGN.md` design and decisions · `docs/evidencia.md` the numbers · `docs/img/` the pictures of this README
- `LICENSE` MIT license · `CHANGELOG.md` one entry per change, always · `todo.md` ac's ideas and to-dos

</details>
