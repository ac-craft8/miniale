#!/usr/bin/env python3
"""PreToolUse hook on Bash: check a `git commit` before it runs.

Mission: stop commits signed by an AI or with code but no CHANGELOG.
One-shot: reads one hook input, answers, exits 0.

Denies the commit when:
1. its message signs an AI as co-author (Co-Authored-By: Claude...,
   «Generated with Claude Code», 🤖): the user forbids AI attribution;
2. it commits code files without CHANGELOG.md, in a repo that has a
   CHANGELOG.md at its root, unless the message says [skip-changelog].
Staged files are read with git, plus what a `git add` or `commit -a`
in the same command will stage. Fails open: on any error or doubt it
prints nothing and exits 0.
"""

import json
import os
import re
import shlex
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import registro  # noqa: E402  (same folder)

SKIP = "[skip-changelog]"

# AI names that must not sign a commit, and the usual footers.
IA = (r"claude|anthropic|openai|chatgpt|gpt-?\d|copilot|gemini|codex|"
      r"cursor|devin|\bai\b|\bia\b|\bbot\b|\bllm\b")
FIRMA_IA = [
    re.compile(r"co-authored-by:[^\n]*(?:" + IA + r")", re.I),
    re.compile(r"generated\s+(?:with|by)\b[^\n]{0,40}(?:" + IA + r")", re.I),
    re.compile("\U0001F916"),
]

CODIGO = {
    "py", "pyw", "js", "mjs", "cjs", "ts", "tsx", "jsx", "vue", "svelte",
    "c", "h", "cc", "cpp", "cxx", "hpp", "hh", "ino", "s", "asm", "ld",
    "go", "rs", "java", "kt", "kts", "scala", "groovy", "gradle", "swift",
    "m", "mm", "cs", "rb", "php", "pl", "pm", "lua", "r", "dart", "zig",
    "nim", "ex", "exs", "erl", "hs", "ml", "clj", "sh", "bash", "zsh",
    "fish", "ps1", "bat", "cmd", "sql", "v", "sv", "vhd", "vhdl", "cmake",
    "mk",
}
CODIGO_NOMBRES = {"makefile", "dockerfile", "cmakelists.txt", "rakefile"}

# git commit options that take a value in the next word.
CON_VALOR = {"-m", "--message", "-F", "--file", "-C", "--reuse-message",
             "-c", "--reedit-message", "--author", "--date", "-t",
             "--template", "--fixup", "--squash", "--trailer", "--cleanup",
             "--pathspec-from-file"}
GIT_GLOBAL_CON_VALOR = {"-C", "-c", "--git-dir", "--work-tree",
                        "--namespace"}
ENVOLTURAS = {"sudo", "env", "nohup", "time", "nice", "command", "exec",
              "timeout"}
OPERADOR = re.compile(r"^[;&|()<>\n]+$")
TIEMPO = 2


def es_codigo(path: str) -> bool:
    """Return True when path looks like a program file."""
    name = os.path.basename(path).lower()
    if name in CODIGO_NOMBRES:
        return True
    return "." in name and name.rsplit(".", 1)[-1] in CODIGO


def git(cwd: str, *args: str) -> list:
    """Run git in cwd and return its output lines ([] on failure)."""
    proc = subprocess.run(["git", "-C", cwd] + list(args),
                          capture_output=True, text=True, timeout=TIEMPO)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr)
    return [line for line in proc.stdout.splitlines() if line.strip()]


def segmentos(cmd: str) -> list:
    """Split a shell command into simple commands (lists of words)."""
    lexer = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    out, actual = [], []
    for token in lexer:
        if OPERADOR.match(token):
            if actual:
                out.append(actual)
            actual = []
        else:
            actual.append(token)
    if actual:
        out.append(actual)
    return out


def sin_envoltura(words: list) -> list:
    """Drop VAR=value and wrapper words such as sudo or env."""
    while words:
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0]):
            words = words[1:]
        elif os.path.basename(words[0]) in ENVOLTURAS:
            first = os.path.basename(words[0])
            words = words[1:]
            while words and words[0].startswith("-"):
                words = words[1:]
            if first == "timeout" and words:
                words = words[1:]
        else:
            break
    return words


def git_sub(words: list, cwd: str):
    """Return (subcommand, its args, cwd) for a git command, or None."""
    if not words or os.path.basename(words[0]) != "git":
        return None
    i = 1
    while i < len(words) and words[i].startswith("-"):
        if words[i] == "-C" and i + 1 < len(words):
            cwd = os.path.join(cwd, os.path.expanduser(words[i + 1]))
        i += 2 if words[i] in GIT_GLOBAL_CON_VALOR else 1
    if i >= len(words):
        return None
    return words[i], words[i + 1:], cwd


def leer_commit(args: list, cwd: str):
    """Return (message text, -a used, pathspec files) of git commit."""
    mensaje, todo, rutas, i = [], False, [], 0
    while i < len(args):
        arg = args[i]
        if arg == "--":
            rutas += args[i + 1:]
            break
        name, _, value = arg.partition("=")
        if arg.startswith("--") and value and name in CON_VALOR:
            if name in ("--message", "--trailer"):
                mensaje.append(value)
            if name == "--file":
                mensaje.append(leer_archivo(cwd, value))
        elif arg in CON_VALOR:
            value = args[i + 1] if i + 1 < len(args) else ""
            if arg in ("-m", "--message", "--trailer"):
                mensaje.append(value)
            if arg in ("-F", "--file"):
                mensaje.append(leer_archivo(cwd, value))
            i += 1
        elif re.match(r"^-[a-zA-Z]+$", arg):
            letters = arg[1:]
            todo = todo or "a" in letters.split("m")[0].split("F")[0]
            for flag in ("m", "F"):
                if flag in letters:
                    rest = letters[letters.index(flag) + 1:]
                    value = rest or (args[i + 1] if i + 1 < len(args)
                                     else "")
                    mensaje.append(value if flag == "m"
                                   else leer_archivo(cwd, value))
                    if not rest:
                        i += 1
                    break
        elif arg in ("--all",):
            todo = True
        elif not arg.startswith("-"):
            rutas.append(arg)
        i += 1
    return "\n".join(mensaje), todo, rutas


def leer_archivo(cwd: str, path: str) -> str:
    """Return the text of a message file, or "" if unreadable."""
    try:
        if path == "-":
            return ""
        with open(os.path.join(cwd, path), encoding="utf-8") as handle:
            return handle.read(100000)
    except Exception as exc:
        registro.error(os.environ.get("CLAUDE_PLUGIN_DATA", ""),
                       "guardia_commit.leer_archivo", exc)
        return ""


def firma_ia(texto: str) -> str:
    """Return the AI attribution found in texto, or ""."""
    for rx in FIRMA_IA:
        found = rx.search(texto)
        if found:
            return found.group(0).strip()[:60]
    return ""


def revisar(cmd: str, cwd: str) -> str:
    """Return the deny reason for a Bash command, or "" to allow."""
    if "commit" not in cmd:
        return ""
    try:
        segs = segmentos(cmd)
    except ValueError as exc:
        # Odd quoting: cannot read the command, so let it run.
        registro.error(os.environ.get("CLAUDE_PLUGIN_DATA", ""),
                       "guardia_commit.segmentos", exc)
        return ""
    added, aqui = [], cwd
    for raw in segs:
        words = sin_envoltura(raw)
        if len(words) >= 2 and words[0] == "cd":
            aqui = os.path.join(aqui, os.path.expanduser(words[1]))
            continue
        parsed = git_sub(words, aqui)
        if not parsed:
            continue
        sub, args, repo = parsed
        if sub == "add":
            added.append((repo, args))
            continue
        if sub != "commit":
            continue
        mensaje, todo, rutas = leer_commit(args, repo)
        firma = firma_ia(mensaje) or firma_ia(cmd)
        if firma:
            return ("miniale: el mensaje del commit firma a una IA "
                    "(«{}»). el usuario lo prohíbe: quita esa línea (sin "
                    "Co-Authored-By ni «Generated with») y vuelve a hacer "
                    "el commit. / The commit message is signed by an AI, "
                    "which the user forbids: remove that line and commit "
                    "again.".format(firma))
        if SKIP in mensaje or SKIP in cmd:
            return ""
        return falta_changelog(repo, todo, rutas, added)
    return ""


def falta_changelog(repo: str, todo: bool, rutas: list,
                    added: list) -> str:
    """Return the deny reason when code goes in without CHANGELOG.md."""
    try:
        root = git(repo, "rev-parse", "--show-toplevel")[0]
    except Exception as exc:
        # Not a git repo (or git is missing): nothing to check.
        registro.error(os.environ.get("CLAUDE_PLUGIN_DATA", ""),
                       "guardia_commit.sin_repo", exc)
        return ""
    if not os.path.isfile(os.path.join(root, "CHANGELOG.md")):
        return ""
    files = set(git(repo, "diff", "--cached", "--name-only"))
    files.update(rutas)
    if todo:
        files.update(git(repo, "diff", "--name-only"))
    for where, args in added:
        paths = [a for a in args if not a.startswith("-")]
        if any(a in ("-A", "--all", "-u", "--update") for a in args) or \
                any(p in (".", ":/", "*") for p in paths):
            files.update(line[3:].split(" -> ")[-1] for line in
                         git(where, "status", "--porcelain"))
        files.update(paths)
    codigo = sorted(f for f in files if es_codigo(f))
    if not codigo or any(os.path.basename(f).lower() == "changelog.md"
                         for f in files):
        return ""
    muestra = ", ".join(os.path.basename(f) for f in codigo[:3])
    return ("miniale: este commit lleva código ({0}) sin CHANGELOG.md. "
            "Agrega una entrada arriba en CHANGELOG.md y súmala al commit "
            "(git add CHANGELOG.md), o pon {1} en el mensaje si de verdad "
            "no aplica. / This commit has code but no CHANGELOG.md entry: "
            "add one at the top, in the language of the repo, and include "
            "it (git add CHANGELOG.md), or put {1} in the message if it "
            "really does not apply.".format(muestra, SKIP))


def main() -> int:
    """Read the hook input, print a deny decision if needed, return 0."""
    datos = os.environ.get("CLAUDE_PLUGIN_DATA", "")
    try:
        data = json.loads(sys.stdin.read() or "{}")
        if data.get("tool_name") != "Bash":
            return 0
        cmd = str((data.get("tool_input") or {}).get("command", ""))
        porque = revisar(cmd, data.get("cwd") or os.getcwd())
        if porque:
            registro.anotar(datos, "commit_niega", porque=porque[:200])
            sys.stdout.write(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": porque,
            }}, ensure_ascii=False))
            sys.stdout.flush()
    except Exception as exc:
        # Fail open: a broken input, a slow git or a bug never blocks.
        registro.error(datos, "guardia_commit", exc)
    return 0


if __name__ == "__main__":
    sys.exit(main())
