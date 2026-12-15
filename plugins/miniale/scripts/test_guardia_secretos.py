"""Check guardia_secretos.py with fake stdin JSON and scratch git repos.

Every fake key is built at run time by joining pieces: no key-like
literal may sit in this file, or the lock would stop our own commits.
"""

import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
GUARDIA = os.path.join(HERE, "guardia_secretos.py")
sys.path.insert(0, HERE)

# The plugin must serve anyone: the person is «el usuario», not «ac».
WORD_AC = re.compile(r"\bac\b")

# 32 mixed characters: the body of most fake keys.
MEZCLA = "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6"
# A made-up password with digits that no marker word touches.
CLAVE = "Sup3r" + "S3cret99"


def sh(cwd, *args):
    """Run a git command in cwd quietly."""
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t"]
                   + list(args), cwd=cwd, check=True, capture_output=True)


def claves():
    """Return (type named in the message, fake key) pairs, built now."""
    return [
        ("OpenAI", "sk-" + MEZCLA),
        ("OpenAI", "sk-" + "proj-" + MEZCLA),
        ("Anthropic", "sk-" + "ant-" + "api03-" + MEZCLA + "_-"),
        ("AWS", "AKIA" + "Q7XK2M9WZR4TB8NC"),
        ("AWS", "ASIA" + "Q7XK2M9WZR4TB8NC"),
        ("GitHub", "ghp_" + MEZCLA + "wxyz"),
        ("GitHub", "gho_" + MEZCLA + "wxyz"),
        ("GitHub", "ghu_" + MEZCLA + "wxyz"),
        ("GitHub", "ghs_" + MEZCLA + "wxyz"),
        ("GitHub", "ghr_" + MEZCLA + "wxyz"),
        ("GitHub", "github_pat_" + "11ABCDEFG0_" + MEZCLA + MEZCLA),
        ("Google", "AIza" + "Sy" + MEZCLA + "x"),
        ("Google", "GOCSPX-" + MEZCLA[:28]),
        ("Stripe", "sk_" + "live_" + MEZCLA[:24]),
        ("Stripe", "rk_" + "live_" + MEZCLA[:24]),
        ("Slack", "xoxb" + "-1234567890-" + "abcdefghij"),
        ("Slack", "https://hooks.slack.com/services/" + "T0123ABCD/"
         + "B0123ABCD/" + MEZCLA[:24]),
        ("Discord", "https://discord.com/api/webhooks/" + "1234567890123"
         + "45678/" + MEZCLA + MEZCLA),
        ("Telegram", "123456789" + ":AA" + MEZCLA),
        ("Hugging Face", "hf_" + MEZCLA),
        ("SendGrid", "SG." + MEZCLA[:22] + "." + MEZCLA + "abc"),
    ]


def llave_privada(clase="RSA PRIVATE KEY"):
    """Return a fake PEM private key block of the given kind."""
    return ("-----BEGIN " + clase + "-----\nMIIBOgIBAAJBAKj34GkxFhD90vc\n"
            "-----END " + clase + "-----\n")


def asignar(formato, nombre, valor):
    """Render one assignment line (name and value stay apart in source)."""
    return formato % (nombre, valor) + "\n"


FORMATOS = ('%s = "%s"', "%s = '%s'", '%s: "%s"', '"%s": "%s"',
            "'%s' => '%s'", '%s := "%s"', 'const %s = `%s`;')


class GuardiaSecretosTest(unittest.TestCase):
    """Cases for scripts/guardia_secretos.py."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = os.path.realpath(self.tmp.name)
        self.tmp_datos = tempfile.TemporaryDirectory()
        self.datos = self.tmp_datos.name
        sh(self.repo, "init", "-q")

    def tearDown(self):
        self.tmp.cleanup()
        self.tmp_datos.cleanup()

    def escribe(self, nombre, texto, binario=False):
        """Write texto to nombre inside the repo and return its path."""
        path = os.path.join(self.repo, nombre)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb" if binario else "w",
                  **({} if binario else {"encoding": "utf-8"})) as handle:
            handle.write(texto)
        return path

    def sube(self, nombre, texto):
        """Write a file and stage it."""
        self.escribe(nombre, texto)
        sh(self.repo, "add", nombre)

    def guardia(self, command, cwd=None, raw=None, tool="Bash", env=None):
        """Run the hook; return the deny reason or "" if it allows."""
        stdin = raw if raw is not None else json.dumps({
            "session_id": "s", "hook_event_name": "PreToolUse",
            "cwd": cwd or self.repo, "tool_name": tool,
            "tool_input": {"command": command}})
        entorno = dict(os.environ, CLAUDE_PLUGIN_DATA=self.datos)
        entorno.update(env or {})
        proc = subprocess.run([sys.executable, GUARDIA], input=stdin,
                              capture_output=True, text=True, timeout=15,
                              env=entorno)
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))
        if not proc.stdout:
            return ""
        decision = json.loads(proc.stdout)["hookSpecificOutput"]
        self.assertEqual(decision["hookEventName"], "PreToolUse")
        self.assertEqual(decision["permissionDecision"], "deny")
        return decision["permissionDecisionReason"]

    def registro(self):
        """Return the raw text of the plugin log ("" if none yet)."""
        path = os.path.join(self.datos, "registro.jsonl")
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8") as handle:
            return handle.read()

    def commit_base(self):
        """Make a first commit with a clean app.py."""
        self.sube("app.py", "print('hola')\n")
        sh(self.repo, "commit", "-qm", "base")

    def test_a_env_files_denied(self):
        """A staged .env or .env.* is denied by name, with the way out."""
        for name in (".env", ".env.local", ".env.production", "sub/.env",
                     ".ENV"):
            with self.subTest(name=name):
                self.sube(name, "A=1\n")
                reason = self.guardia("git commit -m x")
                self.assertIn(name, reason)
                self.assertIn(".gitignore", reason)
                self.assertIn("git restore --staged", reason)
                self.assertIn("git rm --cached", reason)
                sh(self.repo, "rm", "-q", "--cached", name)

    def test_b_example_envs_allowed(self):
        """.env.example, .sample, .template and .dist are not secrets."""
        for name in (".env.example", ".env.sample", ".env.template",
                     ".env.dist"):
            with self.subTest(name=name):
                self.sube(name, "A=\n")
                self.assertEqual(self.guardia("git commit -m x"), "")
                sh(self.repo, "rm", "-q", "--cached", name)

    def test_c_key_files_by_name(self):
        """SSH keys, .netrc, .pgpass, .p12 and .pfx are denied by name."""
        for name in ("id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
                     ".netrc", ".pgpass", "cert.p12", "a/cert.pfx"):
            with self.subTest(name=name):
                self.sube(name, "x\n")
                self.assertIn(name, self.guardia("git commit -m x"))
                sh(self.repo, "rm", "-q", "--cached", name)
        for name in ("id_rsa.pub", "id_ed25519.pub", "netrc.md"):
            with self.subTest(name=name):
                self.sube(name, "x\n")
                self.assertEqual(self.guardia("git commit -m x"), "")
                sh(self.repo, "rm", "-q", "--cached", name)

    def test_d_each_key_type_denied(self):
        """Each known key prefix is denied; the value is never shown."""
        for tipo, clave in claves():
            with self.subTest(tipo=tipo, clave=clave[:6]):
                self.sube("app.py", "x = '%s'\n" % clave)
                reason = self.guardia("git commit -m x")
                self.assertIn(tipo, reason)
                self.assertIn("app.py:1", reason)
                self.assertNotIn(clave, reason)
                self.assertNotIn(clave[6:], self.registro())

    def test_e_private_key_block(self):
        """A PEM private key is denied; a certificate is not."""
        for clase in ("RSA PRIVATE KEY", "PRIVATE KEY", "EC PRIVATE KEY",
                      "OPENSSH PRIVATE KEY", "PGP PRIVATE KEY BLOCK",
                      "ENCRYPTED PRIVATE KEY"):
            with self.subTest(clase=clase):
                self.sube("llave.pem", "# nota\n" + llave_privada(clase))
                reason = self.guardia("git commit -m x")
                self.assertIn("llave privada", reason)
                self.assertIn("llave.pem:2", reason)
                self.assertNotIn("MIIBOgIBAAJBAKj34GkxFhD90vc", reason)
        for clase in ("CERTIFICATE", "PUBLIC KEY"):
            with self.subTest(clase=clase):
                self.sube("llave.pem", "-----BEGIN " + clase + "-----\n"
                          "MIIBOgIBAAJBAKj34GkxFhD90vc\n")
                self.assertEqual(self.guardia("git commit -m x"), "")

    def test_f_add_in_the_same_command(self):
        """A file that git add stages in the same command counts."""
        self.escribe("app.py", "x = '%s'\n" % claves()[0][1])
        self.assertIn("app.py:1", self.guardia(
            "git add app.py && git commit -m x"))
        self.assertIn("app.py:1", self.guardia(
            "git add -A && git commit -m x"))
        self.assertIn("app.py:1", self.guardia(
            "git add . && git commit -m x"))
        self.assertIn("app.py:1", self.guardia(
            "git add --all && git commit -m x"))
        self.assertIn("app.py:1", self.guardia(
            "git add :/ && git commit -m x"))
        self.assertIn("app.py:1", self.guardia(
            "git add '*.py' && git commit -m x"))
        self.assertEqual(self.guardia("git add -u && git commit -m x"), "")

    def test_g_commit_all_and_paths(self):
        """commit -a takes the tracked changes; commit <path> that path."""
        self.commit_base()
        self.escribe("app.py", "x = '%s'\n" % claves()[0][1])
        self.assertEqual(self.guardia("git commit -m x"), "")
        for cmd in ("git commit -am x", "git commit -a -m x",
                    "git commit --all -m x", "git commit -m x app.py",
                    "git add -u && git commit -m x"):
            with self.subTest(cmd=cmd):
                self.assertIn("app.py:1", self.guardia(cmd))

    def test_h_folders_and_directories(self):
        """git add <folder>, cd <dir> and git -C <dir> expand correctly."""
        self.escribe("carpeta/a/app.py", "x = '%s'\n" % claves()[0][1])
        self.escribe("sub/mi archivo.py", "x = '%s'\n" % claves()[3][1])
        for cmd in ("git add carpeta && git commit -m x",
                    "git add carpeta/a && git commit -m x",
                    "cd carpeta && git add . && git commit -m x",
                    "git -C carpeta add . && git -C carpeta commit -m x",
                    "git add -A carpeta && git commit -m x"):
            with self.subTest(cmd=cmd):
                self.assertIn("carpeta/a/app.py:1", self.guardia(cmd))
        self.assertIn("sub/mi archivo.py:1", self.guardia(
            "cd %s/sub && git add . && git commit -m x" % self.repo,
            cwd="/"))
        self.assertIn("sub/mi archivo.py:1", self.guardia(
            "git add 'sub/mi archivo.py' && git commit -m x"))
        self.assertIn("sub/mi archivo.py:1", self.guardia(
            "git add -A && git commit -m x"))

    def test_i_precision(self):
        """A key in a file the commit will not take never stops it."""
        self.commit_base()
        self.sube("limpio.py", "x = 1\n")
        self.escribe("otro.py", "x = '%s'\n" % claves()[0][1])
        self.escribe("sub/dentro.py", "x = 1\n")
        for cmd in ("git commit -m x", "git add limpio.py && git commit -m x",
                    "git add sub && git commit -m x",
                    "cd sub && git add . && git commit -m x",
                    "git add -u && git commit -m x"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.guardia(cmd), "")
        self.assertEqual(self.guardia("git commit -m x limpio.py"), "")
        self.escribe("sub/nuevo.py", "x = '%s'\n" % claves()[0][1])
        self.assertEqual(self.guardia("git add -u sub && git commit -m x"),
                         "")
        self.assertIn("sub/nuevo.py:1", self.guardia(
            "git add sub && git commit -m x"))

    def test_i2_ignored_files(self):
        """A file git ignores is not added, unless -f forces it."""
        self.sube(".gitignore", ".env\nignorado.py\n")
        sh(self.repo, "commit", "-qm", "base")
        self.escribe(".env", "A=1\n")
        self.escribe("ignorado.py", "x = '%s'\n" % claves()[0][1])
        for cmd in ("git commit -m x", "git add . && git commit -m x",
                    "git add -A && git commit -m x",
                    "git add ignorado.py .env && git commit -m x"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.guardia(cmd), "")
        self.assertIn("ignorado.py:1", self.guardia(
            "git add -f ignorado.py && git commit -m x"))
        self.assertIn("ignorado.py:1", self.guardia(
            "git add --force . && git commit -m x"))
        self.assertIn(".env", self.guardia(
            "git add -f .env && git commit -m x"))

    def test_j_staged_copy_is_what_counts(self):
        """The staged blob is read, not the working tree."""
        self.sube("app.py", "x = '%s'\n" % claves()[0][1])
        self.escribe("app.py", "x = 1\n")
        self.assertIn("app.py:1", self.guardia("git commit -m x"))
        sh(self.repo, "add", "app.py")
        self.assertEqual(self.guardia("git commit -m x"), "")
        self.escribe("app.py", "x = '%s'\n" % claves()[0][1])
        self.assertEqual(self.guardia("git commit -m x"), "")

    def test_k_connection_strings(self):
        """scheme://user:KEY@host is denied unless KEY is a marker."""
        for esquema in ("mongodb+srv", "postgres", "mysql", "redis",
                        "amqp", "https"):
            with self.subTest(esquema=esquema):
                url = esquema + "://" + "admin" + ":" + "Xk29fPq7Lm" + \
                    "@" + "db.internal:5432/app"
                self.sube("config.py", "URL = '%s'\n" % url)
                reason = self.guardia("git commit -m x")
                self.assertIn("cadena de conexión", reason)
                self.assertIn("config.py:1", reason)
                self.assertNotIn("Xk29fPq7Lm", reason)
        for clave in ("password", "pass", "xxx", "***", "<password>",
                      "${DB_PASS}", "changeme", "PASSWORD", "$DB_PASS", "KEY",
                      "DB_PASS", "SECRET"):
            with self.subTest(clave=clave):
                self.sube("config.py", "URL = 'postgres://%s:%s@localhost/"
                          "db'\n" % ("user", clave))
                self.assertEqual(self.guardia("git commit -m x"), "")
        self.sube("config.py", "A = 'https://github.com/ac/repo.git'\n"
                  "B = 'ssh://git@host/repo'\nC = 'https://user@host/x'\n")
        self.assertEqual(self.guardia("git commit -m x"), "")

    def test_l_generic_assignment_denied(self):
        """name = "literal" is denied when the name ends in a secret word."""
        pares = (("db_password", CLAVE), ("DB_PASSWD", CLAVE),
                 ("API_KEY", "abc123def456"), ("apiKey", "abc123def456"),
                 ("api-key", "abc123def456"), ("clientSecret", "9f8e7d6c5b4a"),
                 ("secret_key", "Zq8!kd02Lw"), ("auth_token", "tok-4f9a8b7c"),
                 ("access_token", "tok-4f9a8b7c"), ("token", "tok-4f9a8b7c"),
                 ("private_key", "Zq8!kd02Lw"), ("contraseña", "Clave2026!!"),
                 ("clave", "hunter22hunter"), ("mi.secret", "9f8e7d6c5b4a"))
        casos = [(n, v, FORMATOS[i % len(FORMATOS)])
                 for i, (n, v) in enumerate(pares)]
        casos += [(pares[0][0], pares[0][1], f) for f in FORMATOS]
        for nombre, valor, formato in casos:
            with self.subTest(nombre=nombre, formato=formato):
                self.sube("app.py", "# nada\n" + asignar(
                    formato, nombre, valor))
                reason = self.guardia("git commit -m x")
                self.assertIn("app.py:2", reason)
                self.assertNotIn(valor, reason)
                self.assertNotIn(valor, self.registro())

    def test_m_unquoted_in_config_files(self):
        """In .yml, .ini, .cfg, .conf and .properties no quotes needed."""
        casos = {
            "docker-compose.yml": "services:\n  db:\n    environment:\n"
                                  "      POSTGRES_PASSWORD: %s\n",
            "compose.yaml": "environment:\n  - MYSQL_ROOT_PASSWORD=%s\n",
            "setup.ini": "[db]\npassword = %s\n",
            "app.cfg": "[db]\nsecret=%s # prod\n",
            "app.conf": "api_key = %s\n",
            "db.properties": "db.password=%s\n",
        }
        for nombre, molde in casos.items():
            with self.subTest(nombre=nombre):
                self.sube(nombre, molde % CLAVE)
                reason = self.guardia("git commit -m x")
                self.assertIn(nombre + ":", reason)
                self.assertNotIn(CLAVE, reason)
                sh(self.repo, "rm", "-q", "--cached", nombre)
        self.sube("docker-compose.yml", "environment:\n  POSTGRES_PASSWORD: "
                  + CLAVE + "\n")
        self.assertIn("docker-compose.yml:2", self.guardia(
            "git add docker-compose.yml && git commit -m x"))
        self.sube("app.py", "password = %s\n" % CLAVE)
        sh(self.repo, "rm", "-q", "--cached", "docker-compose.yml")
        self.assertEqual(self.guardia("git commit -m x"), "")

    def test_n_markers_and_lookalikes_allowed(self):
        """Placeholders, env reads, i18n text and look-alikes pass."""
        pares = (("password", "your-password-1"),
                 ("api_key", "x" * 12 + "1"), ("token", "*" * 11),
                 ("password", "example-pass-1"), ("secret", "changeme123"),
                 ("password", "Placeholder-1"), ("password", "dummy-pass-1"),
                 ("password", "fakepass123"), ("password", "test-pass-123"),
                 ("token", "<mi-token-1>"), ("api_key", "${" + "API_KEY_1}"),
                 ("token", "{{" + "token_1}}"), ("password", "%s-%s-%s-%s"),
                 ("api_key", "OPENAI_API_KEY"),
                 ("token", "ANTHROPIC_API_KEY_2"),
                 ("password", "Contraseña"), ("password", "¿Contraseña?"),
                 ("password", "Contraseña incorrecta"),
                 ("token", "access_token"), ("password", "password-reset"),
                 ("secret", "client-secret-name"),
                 ("tokenizer", "abc12345xyz"),
                 ("max_tokens", "12345678"), ("tokens", "12345678"),
                 ("token", "https://api.x.com/oauth2/token"),
                 ("token", "/etc/secrets/token-1"), ("password", "short1"),
                 ("password_field", CLAVE), ("secreto", CLAVE))
        self.sube("app.py", "".join(asignar('%s = "%s"', n, v)
                                    for n, v in pares))
        self.assertEqual(self.guardia("git commit -m x"), "")
        linea_i18n = asignar('"%s": "%s"', "password", "Contraseña")
        self.sube("es.json", "{\n" + linea_i18n + "}\n")
        self.assertEqual(self.guardia("git commit -m x"), "")
        self.sube("docker-compose.yml", "e:\n  A_PASSWORD: ${DB_PASS}\n"
                  "  B_PASSWORD: changeme123\n  C_PASSWORD: DB_PASSWORD_1\n"
                  "  D_PASSWORD: *default_1\n  E_PASSWORD: short\n"
                  "  F_TOKEN: !secret_name_1\n")
        self.assertEqual(self.guardia("git commit -m x"), "")

    def test_o_env_reads_allowed(self):
        """Reading a secret from the environment is the right way."""
        lineas = ('token = os.environ["TOKEN_1"]\n',
                  "const token = process.env.TOKEN_1;\n",
                  'password = os.getenv("DB_PASS") or "fallback-12345"\n',
                  'password = os.environ.get("DB_PASS", "fallback-1234")\n',
                  'const apiKey = process.env.KEY || "fallback-12345";\n')
        self.sube("app.py", "".join(lineas))
        self.assertEqual(self.guardia("git commit -m x"), "")

    def test_p_lookalike_keys_allowed(self):
        """Short, placeholder or test keys are not real secrets."""
        lineas = ("sk-" + "x" * 40, "sk-" + "xxxx" * 10, "sk-" + "a" * 40,
                  "sk-" + "short1", "task-" + MEZCLA, "AKIA" + "SHORT1",
                  "sk_" + "test_" + MEZCLA[:24], "rk_" + "test_" + MEZCLA,
                  "ghp_" + "short", "hf_" + "short", "SG." + "short")
        self.sube("app.py", "".join("x = '%s'\n" % n for n in lineas))
        self.assertEqual(self.guardia("git commit -m x"), "")

    def test_q_permitir_skips_one_line(self):
        """«miniale:permitir» skips that line only."""
        clave = claves()[0][1]
        self.sube("app.py", "x = '%s'  # miniale:permitir\n" % clave)
        self.assertEqual(self.guardia("git commit -m x"), "")
        self.sube("app.py", "x = '%s'  # miniale:permitir\ny = '%s'\n"
                  % (clave, clave))
        self.assertIn("app.py:2", self.guardia("git commit -m x"))
        self.sube("app.py", asignar('%s = "%s"  // miniale:permitir',
                                    "password", CLAVE))
        self.assertEqual(self.guardia("git commit -m x"), "")

    def test_r_binary_and_big_files_skipped(self):
        """Binary files and text over 1 MB are not scanned for content."""
        clave = claves()[0][1].encode()
        self.escribe("datos.bin", b"\x00\x01" + clave, binario=True)
        sh(self.repo, "add", "datos.bin")
        self.assertEqual(self.guardia("git commit -m x"), "")
        grande = ("a" * 79 + "\n") * 14000 + "x = '%s'\n" % claves()[0][1]
        self.sube("grande.txt", grande)
        self.assertEqual(self.guardia("git commit -m x"), "")
        self.escribe("grande2.txt", "x = '%s'\n" % claves()[0][1] + grande)
        self.assertEqual(self.guardia(
            "git add grande2.txt && git commit -m x"), "")
        self.escribe("db.p12", b"\x00\x01", binario=True)
        sh(self.repo, "add", "db.p12")
        self.assertIn("db.p12", self.guardia("git commit -m x"))

    def test_s_not_a_commit(self):
        """Other commands, other tools and quoted text pass untouched."""
        self.sube(".env", "A=1\n")
        for cmd in ("git status", "echo 'git commit -m x'", "git log",
                    "git add .env", "grep commit README.md", ""):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.guardia(cmd), "")
        self.assertEqual(self.guardia("git commit -m x", tool="Edit"), "")
        self.assertEqual(self.guardia("git commit -m x", tool="Write"), "")

    def test_t_outside_a_repo_and_nothing_staged(self):
        """No repo, or nothing to commit: allow."""
        with tempfile.TemporaryDirectory() as fuera:
            self.assertEqual(self.guardia("git commit -m x",
                                          cwd=os.path.realpath(fuera)), "")
        self.assertEqual(self.guardia("git commit -m x", cwd="/"), "")
        self.assertEqual(self.guardia("git commit -m x"), "")

    def test_u_fail_open_and_log(self):
        """Bad input, odd quoting or no git: allow, exit 0, log it."""
        self.sube(".env", "A=1\n")
        for raw in ("", "no es json", "[]", "{\"tool_name\": \"Bash\"}"):
            with self.subTest(raw=raw):
                self.assertEqual(self.guardia("", raw=raw), "")
        self.assertEqual(self.guardia("git commit -m 'sin cerrar"), "")
        self.assertIn('"evento": "error"', self.registro())
        self.assertEqual(self.guardia("git commit -m x",
                                      env={"PATH": "/nonexistent"}), "")
        filas = [json.loads(f) for f in self.registro().splitlines()]
        self.assertTrue(all(f["evento"] == "error" for f in filas))
        self.assertTrue(all(f["script"].startswith("guardia_secretos")
                            for f in filas))

    def test_v_log_has_no_secret(self):
        """A denial leaves one «secretos_niega» line, never the value."""
        clave = claves()[0][1]
        self.sube("app.py", "x = '%s'\n" % clave)
        self.guardia("git commit -m x")
        filas = [json.loads(f) for f in self.registro().splitlines()]
        self.assertEqual([f["evento"] for f in filas], ["secretos_niega"])
        self.assertNotIn(clave, json.dumps(filas))
        self.assertNotIn(clave[5:], json.dumps(filas))

    def test_w_message_shape(self):
        """Spanish what, where and how to fix it, plus an English line."""
        lineas = ["# linea %d\n" % n for n in range(1, 12)]
        self.sube("sub/app.py", "".join(lineas) + "x = '%s'\n"
                  % claves()[0][1])
        reason = self.guardia("git commit -m x")
        self.assertTrue(reason.startswith(
            "miniale: este commit compartiría un secreto (posible llave "
            "de OpenAI en sub/app.py:12)."), reason)
        for texto in (".env", ".gitignore", "os.environ", "process.env",
                      "repite el commit", "miniale:permitir", "usuario",
                      "This commit would share a secret"):
            self.assertIn(texto, reason)
        self.sube("otro.py", "x = '%s'\n" % claves()[3][1])
        reason = self.guardia("git commit -m x")
        self.assertIn("compartiría 2 secretos", reason)
        self.assertIn("sub/app.py:12", reason)
        self.assertIn("otro.py:1", reason)
        self.sube(".env", "A=1\n")
        self.assertIn("git restore --staged .env", self.guardia(
            "git commit -m x"))

    def test_x_caps_on_files_and_time(self):
        """Over the file cap or the deadline: names still checked, log it."""
        import guardia_secretos
        for n in range(5):
            self.sube("f%d.py" % n, "x = 1\n")
        self.sube("f9.py", "x = '%s'\n" % claves()[0][1])
        entorno = {"CLAUDE_PLUGIN_DATA": self.datos}
        with mock.patch.dict(os.environ, entorno), \
                mock.patch.object(guardia_secretos, "MAX_ARCHIVOS", 3):
            self.assertEqual(guardia_secretos.revisar(
                "git commit -m x", self.repo), "")
        self.assertIn("secretos_tope", self.registro())
        self.sube(".env", "A=1\n")
        with mock.patch.dict(os.environ, entorno), \
                mock.patch.object(guardia_secretos, "MAX_ARCHIVOS", 3):
            self.assertIn(".env", guardia_secretos.revisar(
                "git commit -m x", self.repo))
        sh(self.repo, "rm", "-q", "--cached", ".env")
        with mock.patch.dict(os.environ, entorno):
            self.assertEqual(guardia_secretos.revisar(
                "git commit -m x", self.repo, limite=time.monotonic() - 1),
                "")
            self.assertIn("f9.py:1", guardia_secretos.revisar(
                "git commit -m x", self.repo))
        # Own code is read first, downloaded libraries (node_modules) last.
        sh(self.repo, "rm", "-rq", "--cached", ".")
        for n in range(4):
            self.sube("node_modules/p%d.js" % n, "x = 1\n")
        self.sube("src/app.py", "x = '%s'\n" % claves()[0][1])
        with mock.patch.dict(os.environ, entorno), \
                mock.patch.object(guardia_secretos, "MAX_ARCHIVOS", 3):
            self.assertIn("src/app.py:1", guardia_secretos.revisar(
                "git commit -m x", self.repo))
        # The real cap reads a commit of 400 files to its last file.
        for n in range(400):
            self.escribe("g/%03d.py" % n, "x = 1\n")
        self.escribe("g/999.py", "x = '%s'\n" % claves()[0][1])
        sh(self.repo, "add", "g")
        with mock.patch.dict(os.environ, entorno):
            self.assertIn("g/999.py:1", guardia_secretos.revisar(
                "git commit -m x", self.repo))

    def test_x2_hostile_text_is_fast(self):
        """Odd 1 MB texts are scanned in well under the 5 s of the hook."""
        import guardia_secretos
        casos = ("sk-" * 340000, ("token:" * 170000) + " x y",
                 ("password='" + "a" * 50 + " ") * 15000,
                 "x://" + "a:" * 400000, "-----BEGIN " + "A" * 900000)
        for texto in casos:
            with self.subTest(texto=texto[:12]):
                inicio = time.monotonic()
                guardia_secretos.buscar_texto(texto[:1024 * 1024], True)
                self.assertLess(time.monotonic() - inicio, 2.0)

    def test_y_wired_in_hooks(self):
        """hooks.json runs it on Bash with a timeout of 5 s or less."""
        with open(os.path.join(ROOT, "hooks", "hooks.json"),
                  encoding="utf-8") as handle:
            hooks = json.load(handle)
        groups = hooks["hooks"]["PreToolUse"]
        entry = [(g["matcher"], h) for g in groups for h in g["hooks"]
                 if "guardia_secretos.py" in h["command"]]
        self.assertEqual(len(entry), 1)
        self.assertEqual(entry[0][0], "Bash")
        script = '"${CLAUDE_PLUGIN_ROOT}/scripts/guardia_secretos.py"'
        self.assertEqual(entry[0][1]["command"],
                         "python3 {0} || python {0}".format(script))
        self.assertLessEqual(entry[0][1]["timeout"], 5)
        self.assertEqual(len(groups), 3)
        self.assertIn("secrets guard", hooks["description"])
        # On Windows python3 may be the Microsoft Store shortcut, which
        # only fails: each of the three hooks must still deny, through
        # python. When python3 works, python must never run (it would
        # find stdin already read).
        self.sube("app.py", "x = '%s'\n" % claves()[0][1])
        subprocess.run([sys.executable, os.path.join(HERE, "modo.py"),
                        "lectura", "--sesion", "s", "--datos", self.datos],
                       check=True, capture_output=True, timeout=10)
        stdin = json.dumps({
            "session_id": "s", "hook_event_name": "PreToolUse",
            "cwd": self.repo, "tool_name": "Bash", "tool_input": {
                "command": "git commit -m 'x\n\nCo-Authored-By: Claude'"}})
        binario = os.path.join(self.datos, "bin")
        marca = os.path.join(self.datos, "python_corrio")
        os.makedirs(binario)
        entorno = dict(os.environ, CLAUDE_PLUGIN_DATA=self.datos,
                       CLAUDE_PLUGIN_ROOT=os.path.abspath(ROOT),
                       PATH=binario + os.pathsep + os.environ["PATH"])
        real = 'exec "%s" "$@"' % sys.executable
        for caso, python3, python in (
                ("python3 fails", "exit 49", real),
                ("python3 works", real, ': > "%s"; exit 1' % marca)):
            for nombre, cuerpo in (("python3", python3), ("python", python)):
                path = os.path.join(binario, nombre)
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write("#!/bin/sh\n%s\n" % cuerpo)
                os.chmod(path, 0o755)
            for hook in [h for g in groups for h in g["hooks"]]:
                with self.subTest(caso=caso, hook=hook["command"]):
                    proc = subprocess.run(
                        ["sh", "-c", hook["command"]], input=stdin,
                        env=entorno, capture_output=True, text=True,
                        timeout=15)
                    self.assertEqual(proc.returncode, 0)
                    self.assertEqual(json.loads(proc.stdout)[
                        "hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertFalse(os.path.exists(marca))

    def test_z_house_rules(self):
        """Importable, ≤79 columns, a docstring per def, header, ours ok."""
        proc = subprocess.run(
            [sys.executable, "-B", "-c", "import guardia_secretos"],
            cwd=self.repo, capture_output=True, text=True, timeout=10,
            env=dict(os.environ, PYTHONPATH=HERE))
        self.assertEqual((proc.returncode, proc.stdout, proc.stderr),
                         (0, "", ""))
        self.assertEqual(os.listdir(self.repo), [".git"])
        for path in (GUARDIA, os.path.join(HERE, os.path.basename(__file__))):
            with open(path, encoding="utf-8") as handle:
                texto = handle.read()
            with self.subTest(path=os.path.basename(path)):
                largas = [n for n, linea in enumerate(
                    texto.splitlines(), 1) if len(linea) > 79]
                self.assertEqual(largas, [])
        with open(GUARDIA, encoding="utf-8") as handle:
            texto = handle.read()
        arbol = ast.parse(texto)
        sin_doc = [n.name for n in ast.walk(arbol)
                   if isinstance(n, ast.FunctionDef)
                   and not ast.get_docstring(n)]
        self.assertEqual(sin_doc, [])
        cabecera = ast.get_docstring(arbol)
        self.assertIn("Mission:", cabecera)
        self.assertIn("One-shot", cabecera)
        self.assertIsNone(WORD_AC.search(texto))
        for nombre in ("guardia_secretos.py", "test_guardia_secretos.py"):
            with open(os.path.join(HERE, nombre), encoding="utf-8") as src:
                self.sube("scripts/" + nombre, src.read())
        self.assertEqual(self.guardia("git commit -m x"), "")


if __name__ == "__main__":
    unittest.main()
