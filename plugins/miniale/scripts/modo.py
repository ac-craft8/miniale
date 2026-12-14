#!/usr/bin/env python3
"""Keep the read-only mode of a session: lectura, libre or estado.

Mission: store and report whether this session may edit files.
One-shot: prints one line and exits 0.

The skill miniale:modo runs it when the user says «no edites» or «evalúa»,
"don't edit" or "evaluate" (lectura), or «aplica», "apply" (libre). The
line it prints is in Spanish and English. guardia_lectura.py reads that state
before each edit. One small file per session under the plugin's data
folder; no file means libre. Never fails: always exits 0.
"""

import json
import os
import re
import sys
import time

# Never leave a __pycache__ inside the installed plugin.
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import registro  # noqa: E402  (same folder)

LECTURA = "lectura"
LIBRE = "libre"

# State files older than this are removed on each change.
VIEJO_S = 7 * 24 * 3600

MENSAJES = {
    LECTURA: ("Modo lectura: nada se edita hasta que el usuario diga "
              "«aplica». / Read-only mode: nothing is edited until the user "
              "says \"apply\"."),
    LIBRE: ("Modo libre: ya se puede editar (con skill miniale:cambio). / "
            "Free mode: editing is allowed (with skill miniale:cambio)."),
}
SIN_DATOS = ("Modo sin guardar (falta la sesión o la carpeta de datos): "
             "sigue la regla a mano. / Mode not saved (no session or data "
             "folder): follow the rule by hand.")


def carpeta(datos: str) -> str:
    """Return the folder that holds one state file per session."""
    return os.path.join(datos, "modo")


def ruta(datos: str, sesion: str) -> str:
    """Return the state file of a session, or "" if it cannot be named."""
    limpia = re.sub(r"[^A-Za-z0-9_-]", "", sesion or "")[:128]
    if not datos or not limpia or "${" in datos:
        return ""
    return os.path.join(carpeta(datos), limpia + ".json")


def leer(datos: str, sesion: str) -> str:
    """Return the mode of a session; libre on any doubt (fail open)."""
    try:
        path = ruta(datos, sesion)
        if not path or not os.path.exists(path):
            return LIBRE
        with open(path, encoding="utf-8") as handle:
            modo = json.load(handle).get("modo")
        return LECTURA if modo == LECTURA else LIBRE
    except Exception as exc:
        registro.error(datos, "modo.leer", exc)
        return LIBRE


def limpiar(datos: str) -> None:
    """Remove state files older than VIEJO_S seconds."""
    try:
        folder = carpeta(datos)
        limite = time.time() - VIEJO_S
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            if os.path.getmtime(path) < limite:
                os.remove(path)
    except Exception as exc:
        registro.error(datos, "modo.limpiar", exc)


def fijar(datos: str, sesion: str, modo: str) -> bool:
    """Store the mode of a session; return False if it could not."""
    path = ruta(datos, sesion)
    if not path:
        return False
    try:
        if modo == LECTURA:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as handle:
                json.dump({"modo": LECTURA,
                           "desde": time.strftime("%Y-%m-%d %H:%M")},
                          handle)
            os.replace(tmp, path)
        elif os.path.exists(path):
            os.remove(path)
        limpiar(datos)
        return True
    except Exception as exc:
        registro.error(datos, "modo.fijar", exc)
        return False


def opcion(args: list, nombre: str, env: str) -> str:
    """Return the value after --nombre in args, else the env variable."""
    if nombre in args:
        i = args.index(nombre)
        if i + 1 < len(args):
            return args[i + 1]
    return os.environ.get(env, "")


def main(argv: list) -> int:
    """Set or show the mode and print one line; always return 0."""
    try:
        args = argv[1:]
        pedido = args[0].strip().lower() if args else "estado"
        datos = opcion(args, "--datos", "CLAUDE_PLUGIN_DATA")
        sesion = opcion(args, "--sesion", "CLAUDE_SESSION_ID")
        if pedido in (LECTURA, LIBRE):
            ok = fijar(datos, sesion, pedido)
            texto = MENSAJES[pedido] if ok else SIN_DATOS
            registro.anotar(datos, "modo", modo=pedido, guardado=ok)
        else:
            texto = "Modo actual: " + MENSAJES[leer(datos, sesion)]
        print(texto)
    except Exception as exc:
        registro.error(os.environ.get("CLAUDE_PLUGIN_DATA", ""), "modo", exc)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
