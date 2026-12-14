#!/usr/bin/env python3
"""PreToolUse hook on Bash: stop a `git commit` that would share a secret.

Mission: deny a commit that carries keys, passwords or private files.
One-shot: reads one hook input, answers, exits 0.

Checks the files the commit would take: the staged ones (read from the
index), the paths of `git commit <paths>`, the tracked changes with -a,
and what each `git add` of the same command stages. Denies when:
1. a file is named like a secret (.env, id_rsa, .netrc, *.p12 ...);
2. a text file (up to 1 MB) holds a private key block, a key with a
   known prefix (OpenAI, AWS, GitHub ...), a connection string with a
   password, or a password / token / secret assigned a literal.
A line marked «miniale:permitir» is skipped. The message names the kind
and the place (file:line), never the value, and says how to fix it.
Fails open: on any error or doubt it prints nothing and exits 0; the
number of files and the time are capped because the hook has 5 s. The
user's own files are read first, downloaded libraries (node_modules,
venv ...) last.
"""

import bisect
import json
import operator
import os
import re
import shlex
import string
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from guardia_commit import (  # noqa: E402  (same folder)
    git, git_sub, leer_commit, segmentos, sin_envoltura)
import registro  # noqa: E402

PERMITIR = "miniale:permitir"
MAX_BYTES = 1024 * 1024        # larger text files are not read
MAX_TOTAL = 8 * MAX_BYTES      # staged text read per commit
MAX_ARCHIVOS = 5000            # files read per commit
MAX_HALLAZGOS = 5              # findings kept per file and in the message
LINEA_CONFIG = 1000            # longer lines of a config file are skipped
BINARIO = 8192                 # a NUL in this many bytes means binary
PRESUPUESTO = 4.0              # seconds for the whole hook (limit is 5)
TIEMPO = 2.0                   # seconds for one git call

EJEMPLOS = {".env.example", ".env.sample", ".env.template", ".env.dist"}
# Downloaded libraries: read after the user's own files.
LIBRERIAS = {"node_modules", "bower_components", "jspm_packages", "vendor",
             "venv", ".venv", "site-packages", "Pods", ".yarn"}
LLAVES_SSH = {"id_rsa", "id_dsa", "id_ecdsa", "id_ed25519"}
CONTRASENAS = {".netrc", ".pgpass"}
CERTIFICADOS = (".p12", ".pfx")
CONFIG = (".yml", ".yaml", ".ini", ".cfg", ".conf", ".properties")

# Characters that, just before a match, mean it sits inside a longer word.
BORDE = frozenset(string.ascii_letters + string.digits + "_")
# Words that show a value is a placeholder, not a real secret.
MARCADOR = re.compile(
    r"your|xxx|\*\*\*|example|changeme|placeholder|dummy|fake|test"
    r"|<[^>]*>|\$\{|\{\{|%s|%\(|^\$\w|^\{\w*\}$", re.I)
# MAYUSCULAS_CON_GUIONES: the name of an environment variable.
NOMBRE_ENTORNO = re.compile(r"^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$")
RUTAS = ("/", "./", "../", "~/", "www.")
PROSA = "¿?¡!.:;,*"
NO_SIMBOLO = "_-."
CLAVES_VACIAS = {"password", "pass", "passwd", "pwd", "secret", "key",
                 "token", "user", "username"}
# KEY, DB_PASS, SECRET_VALUE: a name written in capitals, not a password.
SOLO_MAYUS = re.compile(r"^[A-Z_]+$")
ESPECIALES = "*&!|>{[$%<@~"

# A word that ends a name, then = or :, then the value. Reading the
# environment (os.environ, process.env, getenv) never leaves a literal
# right after the = or :, so it never matches.
NOMBRE = (r"(?:password|passwd|secret[_-]?key|secret|api[_-]?key|token|"
          r"private[_-]?key|contraseña|clave)"
          r"[\"']?[ \t]*(?::=|=>|[:=])[ \t]*")
SK = r"(?=[A-Za-z0-9_-]{0,100}\d)[A-Za-z0-9_-]"


def sin_prefijo(m, linea: str) -> bool:
    """Return True when the match does not start inside a longer word."""
    inicio = m.start()
    return inicio == 0 or m.string[inicio - 1] not in BORDE


def parece_secreto(valor: str) -> bool:
    """Return True when a literal looks like a real secret, not a label."""
    if len(valor) < 8 or MARCADOR.search(valor):
        return False
    if "://" in valor or valor.startswith(RUTAS):
        return False
    if NOMBRE_ENTORNO.match(valor):
        return False
    nucleo = valor.strip(PROSA)
    return any(c.isdigit() or not (c.isalnum() or c in NO_SIMBOLO)
               for c in nucleo)


def valida_uri(m, linea: str) -> bool:
    """Return True when the password of scheme://user:KEY@host is real."""
    clave = m.group(1)
    return (clave.lower() not in CLAVES_VACIAS
            and not SOLO_MAYUS.match(clave) and not MARCADOR.search(clave))


def valida_asigna(m, linea: str) -> bool:
    """Return True for a name = "literal" that holds a real secret."""
    return parece_secreto(m.group(2))


def valida_sin_comillas(m, linea: str) -> bool:
    """Return True for an unquoted name = value that is a real secret."""
    valor = m.group(1)
    return valor[0] not in ESPECIALES and parece_secreto(valor)


# (what it is, pattern, extra check). The first rule that fits a line wins.
REGLAS = [
    ("llave privada", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY"),
     None),
    ("llave de Anthropic", re.compile(r"sk-ant-" + SK + r"{28,}"),
     sin_prefijo),
    ("llave de OpenAI", re.compile(r"sk-" + SK + r"{32,}"), sin_prefijo),
    ("llave de AWS", re.compile(r"(?:AKIA|ASIA)[0-9A-Z]{16}(?![A-Za-z0-9])"),
     sin_prefijo),
    ("token de GitHub", re.compile(
        r"(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})"),
     sin_prefijo),
    ("llave de Google", re.compile(
        r"(?:AIza[0-9A-Za-z_-]{35}(?![0-9A-Za-z_-])|GOCSPX-[0-9A-Za-z_-]{24,})"
    ), sin_prefijo),
    ("llave de Stripe", re.compile(r"[sr]k_live_[0-9A-Za-z]{16,}"),
     sin_prefijo),
    ("token de Slack", re.compile(r"xox[a-z]-[0-9A-Za-z-]{10,}"),
     sin_prefijo),
    ("webhook de Slack", re.compile(
        r"https://hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/"
        r"[A-Za-z0-9]{16,}"), None),
    ("webhook de Discord", re.compile(
        r"https://(?:[a-z]+\.)?discord(?:app)?\.com/api/(?:v\d+/)?webhooks/"
        r"\d{15,}/[A-Za-z0-9_-]{40,}"), None),
    ("token de bot de Telegram", re.compile(
        r"\d{8,10}:AA[A-Za-z0-9_-]{30,}"), sin_prefijo),
    ("token de Hugging Face", re.compile(r"hf_[A-Za-z0-9]{30,}"),
     sin_prefijo),
    ("llave de SendGrid", re.compile(
        r"SG\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}"), sin_prefijo),
    ("cadena de conexión con contraseña", re.compile(
        r"[a-z][a-z0-9+.-]{1,20}://[^\s:/@'\"`]+:([^\s@/'\"`]+)@[^\s'\"`/]+",
        re.I), valida_uri),
    ("contraseña o llave escrita en el código", re.compile(
        NOMBRE + r"([\"'`])([^\"'`\s]{8,})\1", re.I), valida_asigna),
]
# Unquoted values count too in the files of CONFIG (docker-compose ...).
REGLA_SIN_COMILLAS = (
    "contraseña o llave escrita en el código", re.compile(
        NOMBRE + r"([^\s\"'`#;]{8,500})[ \t]*(?:[#;].*)?$", re.I | re.M),
    valida_sin_comillas)


def por_nombre(ruta: str) -> str:
    """Return what a file NAME says it is, or "" for a normal name."""
    base = os.path.basename(ruta).lower()
    if base == ".env" or (base.startswith(".env.") and base not in EJEMPLOS):
        return "archivo .env"
    if base in LLAVES_SSH:
        return "llave privada SSH"
    if base in CONTRASENAS:
        return "archivo de contraseñas"
    if base.endswith(CERTIFICADOS):
        return "certificado con llave privada"
    return ""


def inicios(texto: str) -> list:
    """Return the offset where each line of texto starts."""
    out = [0]
    pos = texto.find("\n")
    while pos != -1:
        out.append(pos + 1)
        pos = texto.find("\n", pos + 1)
    return out


def donde(texto: str, ini: list, pos: int):
    """Return (line number, line text) of the offset pos."""
    n = bisect.bisect_right(ini, pos)
    fin = ini[n] - 1 if n < len(ini) else len(texto)
    return n, texto[ini[n - 1]:fin]


def acotar(texto: str) -> str:
    """Blank the lines over LINEA_CONFIG; line numbers stay the same."""
    return "\n".join(linea if len(linea) <= LINEA_CONFIG else ""
                     for linea in texto.split("\n"))


def buscar_texto(texto: str, config: bool) -> list:
    """Return [(line, what)] for the secrets in texto, one per line."""
    juegos = [(REGLAS, texto)]
    if config:
        juegos.append(([REGLA_SIN_COMILLAS], acotar(texto)))
    hallados = {}
    for reglas, base in juegos:
        ini = inicios(base)
        for que, rx, valida in reglas:
            for m in rx.finditer(base):
                n, linea = donde(base, ini, m.start())
                if n in hallados or PERMITIR in linea:
                    continue
                if valida and not valida(m, linea):
                    continue
                hallados[n] = que
                if len(hallados) >= MAX_HALLAZGOS:
                    return sorted(hallados.items())
    return sorted(hallados.items())


def como_texto(crudo):
    """Return the bytes as text, or None when missing or binary."""
    if crudo is None or b"\0" in crudo[:BINARIO]:
        return None
    return crudo.decode("utf-8", errors="replace")


def correr(cwd: str, args: list, limite: float, entrada=None) -> bytes:
    """Run git in cwd within the time left and return its stdout."""
    resto = limite - time.monotonic()
    if resto <= 0:
        raise TimeoutError("sin tiempo")
    proc = subprocess.run(["git", "-C", cwd] + list(args), input=entrada,
                          capture_output=True, timeout=min(TIEMPO, resto))
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", "replace")[:200])
    return proc.stdout


def lista(cwd: str, args: list, limite: float) -> list:
    """Run git (with -z) and return its NUL-separated names."""
    salida = correr(cwd, args, limite)
    return [os.fsdecode(p) for p in salida.split(b"\0") if p]


def de_status(cwd: str, limite: float) -> list:
    """Return every path of git status, untracked folders expanded."""
    campos = lista(cwd, ["status", "--porcelain", "-z",
                         "--untracked-files=all"], limite)
    rutas, i = [], 0
    while i < len(campos):
        estado, ruta = campos[i][:2], campos[i][3:]
        rutas.append(ruta)
        # A rename or copy is followed by its old path: skip it.
        i += 2 if ("R" in estado or "C" in estado) else 1
    return rutas


def opciones_add(args: list):
    """Return (paths, -A used, -u used, -f used) of git add args."""
    rutas, todo, tracked, forzar, i = [], False, False, False, 0
    while i < len(args):
        arg = args[i]
        if arg == "--":
            rutas += args[i + 1:]
            break
        if arg in ("-A", "--all", "--no-ignore-removal"):
            todo = True
        elif arg in ("-u", "--update"):
            tracked = True
        elif arg in ("-f", "--force"):
            forzar = True
        elif arg == "--pathspec-from-file":
            i += 1
        elif re.match(r"^-[a-zA-Z]+$", arg):
            todo = todo or "A" in arg
            tracked = tracked or "u" in arg
            forzar = forzar or "f" in arg
        elif not arg.startswith("-"):
            rutas.append(arg)
        i += 1
    return rutas, todo, tracked, forzar


def expandir(cwd: str, rutas: list, limite: float, nuevos: bool = True,
             forzar: bool = False) -> list:
    """Return the root-relative files under rutas that are changed."""
    banderas = ["-m"]
    if nuevos:
        banderas += ["-o"] + ([] if forzar else ["--exclude-standard"])
    return lista(cwd, ["ls-files"] + banderas
                 + ["--full-name", "-z", "--"] + list(rutas), limite)


def archivos_de_add(cwd: str, args: list, limite: float) -> list:
    """Return the root-relative files that git add args would stage."""
    rutas, todo, tracked, forzar = opciones_add(args)
    if rutas:
        return expandir(cwd, rutas, limite, nuevos=todo or not tracked,
                        forzar=forzar)
    if todo:
        return de_status(cwd, limite)
    if tracked:
        return lista(cwd, ["diff", "--name-only", "-z", "--diff-filter=d"],
                     limite)
    return []


def leer_indice(root: str, rutas: list, limite: float) -> dict:
    """Return {path: bytes} of the staged copy of each text-sized path."""
    rutas = [r for r in rutas if "\n" not in r]
    if not rutas:
        return {}
    pedir = b"".join(b":" + os.fsencode(r) + b"\n" for r in rutas)
    cabezas = correr(root, ["cat-file", "--batch-check"], limite,
                     pedir).split(b"\n")
    elegidas, total = [], 0
    for ruta, cabeza in zip(rutas, cabezas):
        partes = cabeza.split()
        if len(partes) == 3 and partes[1] == b"blob":
            tam = int(partes[2])
            if tam <= MAX_BYTES and total + tam <= MAX_TOTAL:
                elegidas.append(ruta)
                total += tam
    if not elegidas:
        return {}
    pedir = b"".join(b":" + os.fsencode(r) + b"\n" for r in elegidas)
    crudo = correr(root, ["cat-file", "--batch"], limite, pedir)
    out, pos = {}, 0
    for ruta in elegidas:
        fin = crudo.index(b"\n", pos)
        tam = int(crudo[pos:fin].split()[2])
        out[ruta] = crudo[fin + 1:fin + 1 + tam]
        pos = fin + 1 + tam + 1
    return out


def leer_arbol(root: str, ruta: str):
    """Return the bytes of a working-tree file (None: skip it)."""
    path = os.path.join(root, ruta)
    if os.path.islink(path) or not os.path.isfile(path):
        return None
    if os.path.getsize(path) > MAX_BYTES:
        return None
    with open(path, "rb") as handle:
        return handle.read(MAX_BYTES + 1)


def examinar(root: str, indice: set, arbol: set, limite: float) -> list:
    """Return [(what, path, line)] found in the files of the commit."""
    datos = os.environ.get("CLAUDE_PLUGIN_DATA", "")
    todos = sorted(indice | arbol, key=lambda r: (
        not LIBRERIAS.isdisjoint(r.split("/")), r))
    hallazgos = [(por_nombre(r), r, 0) for r in todos if por_nombre(r)]
    marcados = {h[1] for h in hallazgos}
    pendientes = [r for r in todos if r not in marcados]
    if len(pendientes) > MAX_ARCHIVOS:
        registro.anotar(datos, "secretos_tope", motivo="archivos",
                        total=len(pendientes), tope=MAX_ARCHIVOS)
        pendientes = pendientes[:MAX_ARCHIVOS]
    blobs = leer_indice(root, [r for r in pendientes if r not in arbol],
                        limite)
    for ruta in pendientes:
        if time.monotonic() > limite:
            registro.anotar(datos, "secretos_tope", motivo="tiempo")
            break
        try:
            crudo = leer_arbol(root, ruta) if ruta in arbol \
                else blobs.get(ruta)
            texto = como_texto(crudo)
            if texto is None:
                continue
            for n, que in buscar_texto(texto, ruta.lower().endswith(CONFIG)):
                hallazgos.append((que, ruta, n))
        except Exception as exc:
            # One unreadable file never hides the others.
            registro.error(datos, "guardia_secretos.archivo", exc)
    return hallazgos


def buscar_en_commit(repo: str, todo: bool, rutas: list, adds: list,
                     limite: float) -> list:
    """Return the findings of the files this commit would take."""
    datos = os.environ.get("CLAUDE_PLUGIN_DATA", "")
    try:
        root = git(repo, "rev-parse", "--show-toplevel")[0]
    except Exception as exc:
        # Not a git repo (or git is missing): nothing to check.
        registro.error(datos, "guardia_secretos.sin_repo", exc)
        return []
    try:
        indice = set(lista(root, ["diff", "--cached", "--name-only", "-z",
                                  "--diff-filter=ACMRTU"], limite))
        arbol = set()
        if todo:
            arbol.update(lista(root, ["diff", "--name-only", "-z",
                                      "--diff-filter=d"], limite))
        if rutas:
            arbol.update(expandir(repo, rutas, limite))
        for aqui, args in adds:
            try:
                if git(aqui, "rev-parse", "--show-toplevel")[0] == root:
                    arbol.update(archivos_de_add(aqui, args, limite))
            except (TimeoutError, subprocess.TimeoutExpired):
                raise
            except Exception as exc:
                registro.error(datos, "guardia_secretos.add", exc)
        arbol = {r for r in arbol
                 if os.path.lexists(os.path.join(root, r))}
        return examinar(root, indice, arbol, limite)
    except (TimeoutError, subprocess.TimeoutExpired):
        # Out of time: fail open, but leave a trace.
        registro.anotar(datos, "secretos_tope", motivo="tiempo")
        return []


def razon(hallazgos: list) -> str:
    """Return the deny message for the findings ("" when none)."""
    if not hallazgos:
        return ""
    hallazgos = sorted(set(hallazgos), key=operator.itemgetter(1, 2))
    lugares = []
    for que, ruta, n in hallazgos[:MAX_HALLAZGOS]:
        if n:
            lugares.append("posible {} en {}:{}".format(que, ruta, n))
        else:
            lugares.append("{} en {}".format(que, ruta))
    total = len(hallazgos)
    if total == 1:
        cabeza = "este commit compartiría un secreto ({})".format(lugares[0])
    else:
        resto = " y {} más".format(total - MAX_HALLAZGOS) \
            if total > MAX_HALLAZGOS else ""
        cabeza = "este commit compartiría {} secretos ({}{})".format(
            total, "; ".join(lugares), resto)
    partes = ["miniale: " + cabeza + "."]
    en_codigo = [h for h in hallazgos if h[2]]
    archivos = [h for h in hallazgos if not h[2]]
    if len(en_codigo) == 1:
        partes.append(
            "Ponla en .env, agrega .env a .gitignore y léela del entorno "
            "(os.environ / process.env); luego vuelve a preparar el "
            "archivo (git add) y repite el commit. Si es falsa alarma, "
            "pregúntale al usuario y marca esa línea con «{}».".format(
                PERMITIR))
    elif en_codigo:
        partes.append(
            "Ponlas en .env, agrega .env a .gitignore y léelas del entorno "
            "(os.environ / process.env); luego vuelve a preparar los "
            "archivos (git add) y repite el commit. Si alguna es falsa "
            "alarma, pregúntale al usuario y marca su línea con «{}»."
            .format(PERMITIR))
    if archivos:
        ruta = shlex.quote(archivos[0][1])
        partes.append(
            "Saca {0} del commit sin borrarlo (git restore --staged {0}, "
            "o git rm --cached {0} si ya estaba rastreado) y agrégalo a "
            ".gitignore.".format(ruta))
    partes.append(
        "/ This commit would share a secret (a key, a password or a .env "
        "file) in the files named above: keep it in a git-ignored .env and "
        "out of the commit. If it is a false alarm, ask the user first.")
    return " ".join(partes)


def revisar(cmd: str, cwd: str, limite=None) -> str:
    """Return the deny reason for a Bash command, or "" to allow."""
    if "commit" not in cmd:
        return ""
    if limite is None:
        limite = time.monotonic() + PRESUPUESTO
    try:
        segs = segmentos(cmd)
    except ValueError as exc:
        # Odd quoting: cannot read the command, so let it run.
        registro.error(os.environ.get("CLAUDE_PLUGIN_DATA", ""),
                       "guardia_secretos.segmentos", exc)
        return ""
    adds, aqui, hallazgos = [], cwd, []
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
            adds.append((repo, args))
        elif sub == "commit":
            _, todo, rutas = leer_commit(args, repo)
            hallazgos += buscar_en_commit(repo, todo, rutas, adds, limite)
            adds = []
    return razon(hallazgos)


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
            # The reason has the kind and place only, never the value.
            registro.anotar(datos, "secretos_niega", porque=porque[:200])
            sys.stdout.write(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": porque,
            }}, ensure_ascii=False))
            sys.stdout.flush()
    except Exception as exc:
        # Fail open: a broken input, a slow git or a bug never blocks.
        registro.error(datos, "guardia_secretos", exc)
    return 0


if __name__ == "__main__":
    sys.exit(main())
