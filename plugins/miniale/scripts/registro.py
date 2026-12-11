#!/usr/bin/env python3
"""Append one JSON line per event to the plugin's own log.

Mission: leave a trace of each guard decision and each swallowed error.
Library only: importing it writes nothing.

The log lives at ${CLAUDE_PLUGIN_DATA}/registro.jsonl, one JSON object
per line ({"ts", "evento", ...}). It is capped at MAX_BYTES: when full
it becomes registro.jsonl.1 (the older copy is replaced) and a new file
starts. Commands and commit messages are never logged, only what was
decided and why, so no secret can leak into it.
"""

import json
import os
import time

NOMBRE = "registro.jsonl"
MAX_BYTES = 256 * 1024
LINEA_MAX = 2000


def anotar(datos: str, evento: str, **campos) -> None:
    """Append {ts, evento, **campos} to the log in datos; never raise."""
    try:
        if not datos or "${" in datos:
            return
        os.makedirs(datos, exist_ok=True)
        path = os.path.join(datos, NOMBRE)
        if os.path.exists(path) and os.path.getsize(path) > MAX_BYTES:
            os.replace(path, path + ".1")
        fila = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "evento": evento}
        fila.update(campos)
        linea = json.dumps(fila, ensure_ascii=False, default=str)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(linea[:LINEA_MAX] + "\n")
    except Exception:
        # The log is the last resort: if even it fails, stay silent so
        # a tool call is never blocked by a full or read-only disk.
        pass


def error(datos: str, script: str, exc: BaseException) -> None:
    """Log a swallowed exception of script (type and short text)."""
    anotar(datos, "error", script=script,
           error="{}: {}".format(type(exc).__name__, str(exc)[:200]))
