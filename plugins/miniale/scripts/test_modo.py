"""Check modo.py and the read-only guard hook with fake stdin JSON."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
MODO = os.path.join(HERE, "modo.py")
GUARDIA = os.path.join(HERE, "guardia_lectura.py")
SESION = "abc-123"

# The plugin must serve anyone: the person is «el usuario», not «ac».
WORD_AC = re.compile(r"\bac\b")


def run(script, args=(), stdin="", env=None):
    """Run a script; return (exit code, stdout, stderr)."""
    full = dict(os.environ)
    full.pop("CLAUDE_PLUGIN_DATA", None)
    full.update(env or {})
    proc = subprocess.run([sys.executable, script] + list(args),
                          input=stdin, capture_output=True, text=True,
                          env=full, timeout=10)
    return proc.returncode, proc.stdout, proc.stderr


class ModoTest(unittest.TestCase):
    """Cases for modo.py and guardia_lectura.py."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.datos = self.tmp.name
        self.env = {"CLAUDE_PLUGIN_DATA": self.datos}

    def tearDown(self):
        self.tmp.cleanup()

    def modo(self, pedido, sesion=SESION):
        """Run modo.py like the skill does; return its stdout."""
        code, out, err = run(MODO, [pedido, "--sesion", sesion,
                                    "--datos", self.datos])
        self.assertEqual((code, err), (0, ""))
        return out

    def guardia(self, tool, tool_input, sesion=SESION, env=None, raw=None):
        """Run the hook; return the deny reason or "" if it allows."""
        stdin = raw if raw is not None else json.dumps({
            "session_id": sesion, "hook_event_name": "PreToolUse",
            "tool_name": tool, "tool_input": tool_input,
            "scratchpad_dir": "/home/x/scratch"})
        code, out, err = run(GUARDIA, stdin=stdin,
                             env=self.env if env is None else env)
        self.assertEqual((code, err), (0, ""))
        if not out:
            return ""
        decision = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(decision["hookEventName"], "PreToolUse")
        self.assertEqual(decision["permissionDecision"], "deny")
        return decision["permissionDecisionReason"]

    def test_a_cycle(self):
        """estado → lectura → estado → libre → estado."""
        self.assertIn("libre", self.modo("estado"))
        self.assertIn("lectura", self.modo("lectura"))
        self.assertIn("Modo actual: Modo lectura", self.modo("estado"))
        self.assertIn("libre", self.modo("libre"))
        self.assertIn("Modo actual: Modo libre", self.modo("estado"))
        self.assertEqual(os.listdir(os.path.join(self.datos, "modo")), [])

    def test_b_per_session(self):
        """lectura in one session does not touch another one."""
        self.modo("lectura")
        self.assertIn("libre", self.modo("estado", sesion="otra"))

    def test_c_without_data_or_session(self):
        """No folder or session: says so, exits 0, nothing blocks."""
        code, out, _ = run(MODO, ["lectura"])
        self.assertEqual(code, 0)
        self.assertIn("sin guardar", out)
        self.assertIn("sin guardar", self.modo("lectura", sesion="../"))
        # The skill called with no argument: "$0" stays or bash expands
        # it to "bash"; both only show the mode.
        for pedido in ("$0", "bash", "/bin/bash"):
            with self.subTest(pedido=pedido):
                self.assertIn("Modo actual", self.modo(pedido))

    def test_d_free_mode_allows_everything(self):
        """In libre the hook stays silent, even for rm -rf."""
        self.assertEqual(self.guardia("Bash", {"command": "rm -rf x"}), "")
        self.assertEqual(self.guardia("Edit", {"file_path": "/r/a.py"}), "")

    def test_e_read_only_denies_edits(self):
        """In lectura Edit, Write and NotebookEdit are denied."""
        self.modo("lectura")
        for tool, key in (("Edit", "file_path"), ("Write", "file_path"),
                          ("NotebookEdit", "notebook_path")):
            with self.subTest(tool):
                reason = self.guardia(tool, {key: "/repo/a.py"})
                self.assertIn("«aplica»", reason)
                self.assertIn('"apply"', reason)
                self.assertIn("miniale:modo", reason)

    def test_f_read_only_temp_paths_allowed(self):
        """Temporary folders and the scratchpad stay writable."""
        self.modo("lectura")
        for path in ("/tmp/x.txt", "/home/x/scratch/n.md"):
            with self.subTest(path):
                self.assertEqual(self.guardia("Write", {"file_path": path}),
                                 "")

    def test_g_read_only_bash(self):
        """Mutating Bash is denied; reading Bash runs."""
        self.modo("lectura")
        denied = ["git commit -m x", "git push", "git reset --hard",
                  "rm -rf build", "mv a b", "sed -i s/a/b/ f",
                  "echo hola > notas.txt", "cat a >> b.log",
                  "cd repo && git add a.py", "ls | xargs rm",
                  "FOO=1 rm x", "git branch nueva", "find . -delete",
                  "cp a.py b.py", "git -C repo checkout main"]
        allowed = ["git status", "git diff HEAD~1", "git log --oneline",
                   "ls -la 2>&1 | head", "grep -rn 'rm -rf' .",
                   "python3 x.py 2>/dev/null", "cat a > /tmp/b",
                   "git branch -a", "git stash list", "sed -n 1,5p f",
                   "echo 'a > b'", "cp a.py /tmp/a.py"]
        for cmd in denied:
            with self.subTest(denied=cmd):
                self.assertTrue(self.guardia("Bash", {"command": cmd}))
        for cmd in allowed:
            with self.subTest(allowed=cmd):
                self.assertEqual(self.guardia("Bash", {"command": cmd}), "")

    def test_h_other_tools(self):
        """Read and other tools are never touched."""
        self.modo("lectura")
        self.assertEqual(self.guardia("Read", {"file_path": "/r/a"}), "")

    def test_i_fail_open(self):
        """Bad JSON, empty input or no data folder: allow, exit 0."""
        self.modo("lectura")
        for raw in ("", "no es json", "[]", "{\"tool_name\": 5}"):
            with self.subTest(raw=raw):
                self.assertEqual(self.guardia("Bash", {}, raw=raw), "")
        self.assertEqual(self.guardia("Bash", {"command": "rm x"}, env={}),
                         "")

    def test_k_log(self):
        """Mode changes and denials go to registro.jsonl, no commands."""
        self.modo("lectura")
        self.guardia("Bash", {"command": "rm -rf secreto-123"})
        self.guardia("Bash", {"command": "git status"})
        with open(os.path.join(self.datos, "registro.jsonl"),
                  encoding="utf-8") as handle:
            rows = [json.loads(line) for line in handle]
        self.assertEqual([r["evento"] for r in rows],
                         ["modo", "lectura_niega"])
        self.assertEqual(rows[1]["tool"], "Bash")
        self.assertNotIn("secreto-123", json.dumps(rows))

    def test_l_log_is_capped(self):
        """A full log rolls over to registro.jsonl.1."""
        sys.path.insert(0, HERE)
        import registro
        path = os.path.join(self.datos, "registro.jsonl")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("x" * (registro.MAX_BYTES + 1))
        registro.anotar(self.datos, "prueba")
        self.assertTrue(os.path.exists(path + ".1"))
        self.assertLess(os.path.getsize(path), 200)
        registro.anotar("", "sin carpeta")

    def test_j_hook_and_skill_wired(self):
        """hooks.json runs the guard (timeout ≤5 s); the skill runs modo."""
        with open(os.path.join(ROOT, "hooks", "hooks.json"),
                  encoding="utf-8") as handle:
            hooks = json.load(handle)["hooks"]["PreToolUse"]
        entry = [h for group in hooks for h in group["hooks"]
                 if "guardia_lectura.py" in h["command"]]
        self.assertEqual(len(entry), 1)
        self.assertLessEqual(entry[0]["timeout"], 5)
        matcher = [g["matcher"] for g in hooks
                   if "guardia_lectura.py" in json.dumps(g)][0]
        for tool in ("Edit", "Write", "NotebookEdit", "Bash"):
            self.assertIn(tool, matcher.split("|"))
        with open(os.path.join(ROOT, "skills", "modo", "SKILL.md"),
                  encoding="utf-8") as handle:
            skill = handle.read()
        self.assertIn('scripts/modo.py" "$0" --sesion "${CLAUDE_SESSION_ID}"'
                      ' --datos "${CLAUDE_PLUGIN_DATA}"', skill)
        self.assertIn("\n!`python3", skill)
        # python is the way out where python3 only fails (Windows): each
        # half of the command needs its own permission rule.
        for python in ("python3", "python"):
            self.assertIn('Bash({} "${{CLAUDE_PLUGIN_ROOT}}/scripts/'
                          'modo.py" *)'.format(python), skill)
        command = re.search(r"\n!`([^`]+)`", skill).group(1)
        binario = os.path.join(self.datos, "bin")
        os.makedirs(binario)
        for nombre, cuerpo in (("python3", "exit 49"),
                               ("python", 'exec "%s" "$@"' % sys.executable)):
            path = os.path.join(binario, nombre)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("#!/bin/sh\n%s\n" % cuerpo)
            os.chmod(path, 0o755)
        entorno = dict(os.environ, CLAUDE_PLUGIN_ROOT=os.path.abspath(ROOT),
                       CLAUDE_PLUGIN_DATA=self.datos,
                       CLAUDE_SESSION_ID=SESION,
                       PATH=binario + os.pathsep + os.environ["PATH"])
        proc = subprocess.run(["sh", "-c", command, "lectura"], env=entorno,
                              capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("Modo lectura", proc.stdout)
        self.assertTrue(self.guardia("Edit", {"file_path": "/repo/a.py"}))

    def test_m_speaks_of_the_user(self):
        """Messages and docstrings say «el usuario», never ac."""
        self.assertIn("hasta que el usuario diga «aplica»",
                      self.modo("lectura"))
        self.assertIn('until the user says "apply"', self.modo("lectura"))
        reason = self.guardia("Edit", {"file_path": "/repo/a.py"})
        self.assertIn("el usuario dijo «no edites» o «evalúa»", reason)
        self.assertIn('the user said "don\'t edit" or "evaluate"', reason)
        for path in (MODO, GUARDIA):
            with open(path, encoding="utf-8") as handle:
                with self.subTest(path):
                    self.assertIsNone(WORD_AC.search(handle.read()))


if __name__ == "__main__":
    unittest.main()
