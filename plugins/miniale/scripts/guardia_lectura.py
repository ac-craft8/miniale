#!/usr/bin/env python3
"""PreToolUse hook: in read-only mode, deny edits and mutating Bash.

Mission: block file changes while the user has not said «aplica».
One-shot: reads one hook input, answers, exits 0.

Reads the hook JSON on stdin. When the session is in lectura (set by
the skill miniale:modo after «no edites» or «evalúa»), it denies Edit,
Write and NotebookEdit outside temporary folders, and Bash commands
that clearly change files: git commit/push/reset..., rm, mv, cp,
sed -i, redirections into files. Fails open: on any error or doubt it
prints nothing and exits 0, so the session is never blocked by a bug.
"""

import json
import os
import re
import shlex
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import modo  # noqa: E402  (same folder)
import registro  # noqa: E402

ARCHIVOS = {"Edit", "Write", "NotebookEdit", "MultiEdit"}

RAZON = ("miniale: modo lectura (el usuario dijo «no edites» o «evalúa»): {}. "
         "No cambies archivos. Si hace falta el cambio, dilo en una línea "
         "y pregunta «¿estás listo?»; espera «aplica» y entonces corre la "
         "skill miniale:modo con libre. / Read-only mode (the user said "
         "\"don't edit\" or \"evaluate\"): change no files. If a change is "
         "needed, say so in one line, ask \"ready?\" and wait for "
         "\"apply\". Answer in the user's language.")

# Commands that change files whatever their arguments.
SIEMPRE = {"rm", "rmdir", "mv", "shred", "unlink", "truncate", "chmod",
           "chown", "chgrp", "patch"}

# Commands that change only the paths they name; free inside /tmp.
DESTINO_ULTIMO = {"cp", "ln", "rsync", "install"}
DESTINO_TODOS = {"touch", "mkdir", "tee"}

# Words that run the next word as a command.
ENVOLTURAS = {"sudo", "env", "nohup", "time", "nice", "command", "exec",
              "xargs", "doas", "timeout"}

# git subcommands that change the work tree, the index or the remote.
GIT_MUTA = {"commit", "push", "reset", "checkout", "switch", "restore",
            "rm", "mv", "clean", "rebase", "merge", "cherry-pick",
            "revert", "apply", "am", "pull", "add", "init", "clone",
            "worktree", "submodule", "gc", "prune", "filter-branch"}
GIT_LEE_STASH = {"list", "show"}
GIT_CAMBIA_REF = {
    "branch": {"-d", "-D", "-m", "-M", "-c", "-C", "-f", "-u", "--delete",
               "--move", "--copy", "--force", "--set-upstream-to",
               "--unset-upstream", "--edit-description"},
    "tag": {"-d", "-a", "-s", "-u", "-f", "-m", "-F", "--delete",
            "--annotate", "--sign", "--force"},
}
GIT_LISTA = {"-l", "--list", "-a", "--all", "-r", "--remotes", "-v", "-vv",
             "-n", "--show-current", "--contains", "--merged",
             "--no-merged", "--points-at"}
GIT_OPCION_CON_VALOR = {"-C", "-c", "--git-dir", "--work-tree",
                        "--namespace"}

COMILLAS = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"")
REDIRECCION = re.compile(r"(?:^|[^<>&\d-])(?:\d*|&)>>?\|?\s*([^\s;&|()<>]+)")
SEPARADORES = re.compile(r"\|\||&&|[;|&\n()`{}]|\$\(")


def libre_ruta(path: str, extra: tuple = ()) -> bool:
    """Return True for paths that may change in read-only mode."""
    path = path.replace("\\", "/")
    home = os.path.expanduser("~").replace("\\", "/")
    libres = ("/tmp/", "/dev/", "/var/tmp/", home + "/.claude/plans/",
              home + "/.claude/projects/") + tuple(e for e in extra if e)
    return any(path.startswith(p) for p in libres) or path in (
        "/dev/null", "/dev/stdout", "/dev/stderr")


def sin_comillas(cmd: str) -> str:
    """Replace quoted text with '' so its words are not read as code."""
    return COMILLAS.sub("''", cmd)


def redirige(cmd: str, extra: tuple) -> str:
    """Return the first file a > or >> redirection writes, or ""."""
    for target in REDIRECCION.findall(sin_comillas(cmd)):
        if target == "''" or not libre_ruta(target, extra):
            return target
    return ""


def palabras(segmento: str) -> list:
    """Return the words of one simple command, wrappers skipped."""
    try:
        words = shlex.split(segmento, posix=True)
    except ValueError:
        words = segmento.split()
    while words:
        first = os.path.basename(words[0])
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0]):
            words = words[1:]
        elif first in ENVOLTURAS:
            words = words[1:]
            while words and words[0].startswith("-"):
                words = words[1:]
            if first == "timeout" and words:
                words = words[1:]
        else:
            break
    return words


def git_muta(args: list) -> str:
    """Return the git subcommand if it changes something, else ""."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in GIT_OPCION_CON_VALOR else 1
    if i >= len(args):
        return ""
    sub, rest = args[i], args[i + 1:]
    if sub in GIT_MUTA:
        return sub
    if sub == "stash":
        return "" if rest and rest[0] in GIT_LEE_STASH else sub
    if sub in GIT_CAMBIA_REF:
        if any(a.split("=")[0] in GIT_CAMBIA_REF[sub] for a in rest):
            return sub
        listing = any(a.split("=")[0] in GIT_LISTA for a in rest)
        names = [a for a in rest if not a.startswith("-")]
        return sub if names and not listing else ""
    return ""


def muta(cmd: str, extra: tuple = ()) -> str:
    """Return why a Bash command changes files, or "" if it does not."""
    target = redirige(cmd, extra)
    if target:
        return "redirección que escribe en " + target
    for segmento in SEPARADORES.split(sin_comillas(cmd)):
        words = palabras(segmento.strip())
        if not words:
            continue
        name, args = os.path.basename(words[0]), words[1:]
        paths = [a for a in args if not a.startswith("-")]
        if name in SIEMPRE:
            return name
        if name in DESTINO_ULTIMO and paths and not libre_ruta(
                paths[-1], extra):
            return name
        if name in DESTINO_TODOS and any(
                not libre_ruta(p, extra) for p in paths):
            return name
        if name == "dd" and any(a.startswith("of=") and not libre_ruta(
                a[3:], extra) for a in args):
            return "dd"
        if name in ("sed", "perl") and any(
                a == "--in-place" or a.startswith("--in-place=")
                or re.match(r"^-[a-zA-Z]*i", a) for a in args):
            return name + " -i"
        if name == "find" and any(a in ("-delete", "-exec", "-execdir")
                                  for a in args):
            return "find -delete/-exec"
        if name == "git":
            sub = git_muta(args)
            if sub:
                return "git " + sub
    return ""


def decidir(data: dict, datos: str) -> str:
    """Return the deny reason for this tool call, or "" to let it run."""
    if modo.leer(datos, data.get("session_id", "")) != modo.LECTURA:
        return ""
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input") or {}
    extra = (data.get("scratchpad_dir") or "",)
    if extra[0] and not extra[0].endswith("/"):
        extra = (extra[0] + "/",)
    if tool in ARCHIVOS:
        path = (tool_input.get("file_path")
                or tool_input.get("notebook_path") or "")
        if path and libre_ruta(path, extra):
            return ""
        return "{} en {}".format(tool, path or "un archivo")
    if tool == "Bash":
        return muta(str(tool_input.get("command", "")), extra)
    return ""


def main() -> int:
    """Read the hook input, print a deny decision if needed, return 0."""
    datos = os.environ.get("CLAUDE_PLUGIN_DATA", "")
    try:
        data = json.loads(sys.stdin.read() or "{}")
        porque = decidir(data, datos)
        if porque:
            registro.anotar(datos, "lectura_niega",
                            tool=data.get("tool_name"), porque=porque)
            sys.stdout.write(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": RAZON.format(porque),
            }}, ensure_ascii=False))
            sys.stdout.flush()
    except Exception as exc:
        # Fail open: a broken input or a bug never blocks a tool call.
        registro.error(datos, "guardia_lectura", exc)
    return 0


if __name__ == "__main__":
    sys.exit(main())
