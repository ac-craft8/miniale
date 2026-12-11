#!/usr/bin/env python3
"""Run the eval suite with miniale and the plugins it depends on.

Mission: run `claude plugin eval` with miniale loaded as it is installed.
One-shot: one eval run, then exits with claude's exit code.

`claude plugin eval` loads only the plugin under test, so miniale's
dependencies (superpowers, caveman) are missing and miniale itself does
not load. This copies miniale to a temp folder, copies each installed
dependency into it under _dep/, adds a `plugins:` line to every case
and runs the eval there with --scaffold, --trust-plugin and
--no-publish. Results land in plugins/miniale/evals/results/<time>/ of
this repo; the repo itself never changes and the temp copy is removed.
Extra arguments go to `claude plugin eval` (e.g. --case no-edites).
Each run leaves start and end lines in evals/results/registro.jsonl.

Usage: python3 plugins/miniale/scripts/evals.py --allow-tools Write \\
           Edit Bash --runs 3 --max-cost-usd 5
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import registro  # noqa: E402  (same folder)

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(PLUGIN, "evals", "results")
INSTALADOS = os.path.expanduser("~/.claude/plugins/installed_plugins.json")
DEP = "_dep"
NO_COPIAR = shutil.ignore_patterns("results", "__pycache__", DEP)


def dependencias(plugin: str) -> list:
    """Return the dependency names in plugin's .claude-plugin/plugin.json."""
    path = os.path.join(plugin, ".claude-plugin", "plugin.json")
    with open(path, encoding="utf-8") as handle:
        return list(json.load(handle).get("dependencies", []))


def instalados(registry: str) -> dict:
    """Return {plugin name: install folder} from installed_plugins.json."""
    with open(registry, encoding="utf-8") as handle:
        plugins = json.load(handle).get("plugins", {})
    found = {}
    for key, entries in plugins.items():
        name = key.split("@")[0]
        for entry in entries:
            if entry.get("scope") == "user" and entry.get("installPath"):
                found[name] = entry["installPath"]
    return found


def armar(plugin: str, destino: str, deps: dict) -> str:
    """Copy plugin and each dependency into destino; return the copy."""
    copia = os.path.join(destino, os.path.basename(plugin))
    shutil.copytree(plugin, copia, ignore=NO_COPIAR)
    for name, path in deps.items():
        shutil.copytree(path, os.path.join(copia, DEP, name),
                        ignore=shutil.ignore_patterns(".git"))
    return copia


def marcar_casos(copia: str, deps: dict) -> int:
    """Add a plugins: line to every case of copia; return how many."""
    evals = os.path.join(copia, "evals")
    count = 0
    for case in sorted(os.listdir(evals)):
        folder = os.path.join(evals, case)
        rutas = [os.path.relpath(copia, folder)] + [
            os.path.relpath(os.path.join(copia, DEP, n), folder)
            for n in sorted(deps)]
        linea = "plugins: [{}]\n".format(", ".join(rutas))
        yaml = os.path.join(folder, "case.yaml")
        prose = os.path.join(folder, "prompt.md")
        if os.path.exists(yaml):
            path, ancla = yaml, "schema_version:"
        elif os.path.exists(prose):
            path, ancla = prose, "---"
        else:
            continue
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().split("\n")
        at = next(i for i, l in enumerate(lines) if l.startswith(ancla))
        lines.insert(at + 1, linea.rstrip("\n"))
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        count += 1
    return count


def comando(copia: str, salida: str, extra: list) -> list:
    """Return the claude plugin eval command line for copia."""
    return (["claude", "plugin", "eval", copia, "--trust-plugin",
             "--scaffold", "--no-publish", "--output-dir", salida,
             "--report", os.path.join(salida, "report.html")]
            + list(extra))


def main(argv: list) -> int:
    """Build the temp copy, run the eval, clean up; return exit code."""
    stamp = time.strftime("%Y-%m-%dT%H-%M-%S")
    salida = os.path.join(RESULTS, stamp)
    tmp = tempfile.mkdtemp(prefix="miniale-evals-")
    try:
        todos = instalados(INSTALADOS)
        nombres = dependencias(PLUGIN)
        faltan = [n for n in nombres if n not in todos]
        if faltan:
            print("Faltan dependencias instaladas: " + ", ".join(faltan))
            registro.anotar(RESULTS, "evals_fin", codigo=1,
                            por="faltan " + ", ".join(faltan))
            return 1
        deps = {n: todos[n] for n in nombres}
        copia = armar(PLUGIN, tmp, deps)
        casos = marcar_casos(copia, deps)
        os.makedirs(salida, exist_ok=True)
        registro.anotar(RESULTS, "evals_inicio", salida=stamp,
                        casos=casos, deps=deps, args=argv)
        code = subprocess.call(comando(copia, salida, argv))
        registro.anotar(RESULTS, "evals_fin", codigo=code,
                        por="claude plugin eval terminó")
        print("Resultados: " + salida)
        return code
    except Exception as exc:
        registro.error(RESULTS, "evals.py", exc)
        print("evals.py falló: {}: {}".format(type(exc).__name__, exc))
        registro.anotar(RESULTS, "evals_fin", codigo=1, por="excepción")
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
