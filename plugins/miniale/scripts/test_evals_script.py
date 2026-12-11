"""Check evals.py offline: it builds the copy but never runs a model."""

import json
import os
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import evals  # noqa: E402  (same folder)


def write(path, text):
    """Write text to path, making its folder first."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def read(path):
    """Return the text of path as UTF-8."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


class EvalsScriptTest(unittest.TestCase):
    """Cases for evals.py with a fake plugin and fake installs."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = self.tmp.name
        self.plugin = os.path.join(root, "repo", "mini")
        write(os.path.join(self.plugin, ".claude-plugin", "plugin.json"),
              json.dumps({"name": "mini", "dependencies": ["sp", "cv"]}))
        write(os.path.join(self.plugin, "evals", "uno", "prompt.md"),
              "---\nmax_turns: 3\n---\n\nhola\n")
        write(os.path.join(self.plugin, "evals", "dos", "case.yaml"),
              'schema_version: "1.0"\nname: dos\n')
        write(os.path.join(self.plugin, "evals", "results", "x.json"),
              "{}")
        self.deps = {}
        for name in ("sp", "cv"):
            path = os.path.join(root, "cache", name, "1.0")
            write(os.path.join(path, "skills", "a", "SKILL.md"), name)
            self.deps[name] = path
        self.registry = os.path.join(root, "installed_plugins.json")
        write(self.registry, json.dumps({"version": 2, "plugins": {
            "sp@lab": [{"scope": "user", "installPath": self.deps["sp"]}],
            "cv@lab": [{"scope": "project", "installPath": "/nope"},
                       {"scope": "user", "installPath": self.deps["cv"]}],
        }}))
        self.out = os.path.join(root, "out")
        os.makedirs(self.out)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_reads_dependencies_and_user_installs(self):
        """Names come from plugin.json; paths from the user scope."""
        self.assertEqual(evals.dependencias(self.plugin), ["sp", "cv"])
        self.assertEqual(evals.instalados(self.registry), self.deps)

    def test_b_copy_holds_plugin_and_deps_without_results(self):
        """The copy has the plugin, each dep under _dep/, no results."""
        copia = evals.armar(self.plugin, self.out, self.deps)
        self.assertTrue(os.path.exists(os.path.join(
            copia, "evals", "uno", "prompt.md")))
        self.assertFalse(os.path.exists(os.path.join(
            copia, "evals", "results")))
        for name in self.deps:
            self.assertEqual(read(os.path.join(
                copia, "_dep", name, "skills", "a", "SKILL.md")), name)

    def test_c_every_case_loads_all_plugins(self):
        """Each case gets a plugins: line whose paths resolve right."""
        copia = evals.armar(self.plugin, self.out, self.deps)
        self.assertEqual(evals.marcar_casos(copia, self.deps), 2)
        want = sorted([copia] + [os.path.join(copia, "_dep", n)
                                 for n in self.deps])
        for case, name in (("uno", "prompt.md"), ("dos", "case.yaml")):
            folder = os.path.join(copia, "evals", case)
            lines = read(os.path.join(folder, name)).split("\n")
            with self.subTest(case):
                self.assertTrue(lines[1].startswith("plugins: ["))
                rutas = lines[1][len("plugins: ["):-1].split(", ")
                got = sorted(os.path.normpath(os.path.join(folder, r))
                             for r in rutas)
                self.assertEqual(got, want)
        self.assertNotIn("plugins:", read(os.path.join(
            self.plugin, "evals", "uno", "prompt.md")))

    def test_d_command_scaffolds_and_keeps_results_local(self):
        """The command trusts the copy, scaffolds, never publishes."""
        cmd = evals.comando("/c", "/r", ["--case", "uno"])
        self.assertEqual(cmd[:4], ["claude", "plugin", "eval", "/c"])
        for flag in ("--trust-plugin", "--scaffold", "--no-publish"):
            self.assertIn(flag, cmd)
        self.assertEqual(cmd[cmd.index("--output-dir") + 1], "/r")
        self.assertEqual(cmd[-2:], ["--case", "uno"])


if __name__ == "__main__":
    unittest.main()
