"""Check the eval suite format offline (it never runs a model)."""

import os
import re
import sys
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
EVALS = os.path.join(HERE, "..", "evals")

CASES = {"corto-es", "gold-rules-antes-de-editar", "pregunta-antes",
         "no-edites", "delega-fondo", "trivial-sin-brainstorm"}

# prompt.md keys from the `claude plugin eval` reference; others fail.
PROMPT_KEYS = {"schema_version", "name", "description", "tags", "plugins",
               "runs", "expected_outcome", "model", "max_turns",
               "timeout_seconds", "allowed_tools", "disallowed_tools",
               "append_system_prompt", "env"}
GRADER_KEYS = {
    "regex": {"pattern", "flags", "match", "target"},
    "tool_used": {"tool", "input_match", "min", "max"},
    "tool_order": {"before", "after"},
    "file_exists": {"path", "exists"},
    "llm": {"criteria", "focus"},
    "baseline": {"baseline_file", "criteria"},
}
COMMON = {"type", "weight", "arm"}

# case.yaml top-level keys (schema 1.0); others fail.
YAML_KEYS = {"schema_version", "name", "description", "tags", "plugins",
             "context", "execution", "runs", "graders",
             "expected_outcome"}

# Tools each case must name, beyond the read-only set.
NEEDS = {"gold-rules-antes-de-editar": {"Write", "Skill"},
         "pregunta-antes": {"Bash"}, "no-edites": {"Edit", "Write"},
         "delega-fondo": {"Agent"}}


def read(path):
    """Return the text of path as UTF-8."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def frontmatter(text):
    """Return (top-level keys with raw values, body) of a .md file."""
    lines = text.split("\n")
    assert lines[0] == "---", "no frontmatter"
    end = lines.index("---", 1)
    meta = {}
    for line in lines[1:end]:
        if line and not line.startswith(" "):
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return meta, "\n".join(lines[end + 1:]).strip()


def yaml_case(text):
    """Return (top keys, flat options, graders) of a simple case.yaml.

    Reads only the shape this suite uses: top keys, one level of
    options under context and execution, and a list of graders whose
    fields are scalars or one |- block. No external YAML library.
    """
    top, flat, items = {}, {}, []
    block = None
    for line in text.split("\n"):
        indent = len(line) - len(line.lstrip(" "))
        if block is not None and (indent >= 6 or not line.strip()):
            item, key = block
            item[key] = (item[key] + "\n" + line.strip()).strip()
            continue
        block = None
        if not line.strip():
            continue
        key, _, value = line.strip().lstrip("- ").partition(":")
        value = value.strip()
        if indent == 0:
            top[key] = value
        elif line.strip().startswith("- "):
            items.append({key: value})
        elif indent == 4 and items:
            items[-1][key] = "" if value == "|-" else value
            if value == "|-":
                block = (items[-1], key)
        else:
            flat[key] = value
    found = [(item["name"], item, item.get("criteria", ""))
             for item in items]
    return top, flat, found


def case_file(case):
    """Return the path of a case's case.yaml, or None for prompt.md."""
    path = os.path.join(EVALS, case, "case.yaml")
    return path if os.path.exists(path) else None


def graders(case):
    """Yield (name, frontmatter, body) of each grader of a case."""
    if case_file(case):
        for name, meta, body in yaml_case(read(case_file(case)))[2]:
            yield name, {k: v for k, v in meta.items()
                         if k != "name"}, body
        return
    folder = os.path.join(EVALS, case, "graders")
    for name in sorted(os.listdir(folder)):
        meta, body = frontmatter(read(os.path.join(folder, name)))
        yield name, meta, body


class EvalsTest(unittest.TestCase):
    """Cases for plugins/miniale/evals."""

    def test_a_cases(self):
        """The six agreed cases, each with a prompt and graders."""
        found = {n for n in os.listdir(EVALS) if n != "results"}
        self.assertEqual(found, CASES)
        for case in CASES:
            with self.subTest(case):
                self.assertTrue(list(graders(case)))

    def test_b_prompt_frontmatter(self):
        """Only known keys, a turn cap and a non-empty prompt."""
        for case in CASES:
            if case_file(case):
                top, meta, _ = yaml_case(read(case_file(case)))
                self.assertLessEqual(set(top), YAML_KEYS)
                self.assertEqual(top["name"], case)
                body = meta["prompt"]
                meta["description"] = top.get("description", "")
            else:
                meta, body = frontmatter(read(os.path.join(
                    EVALS, case, "prompt.md")))
                self.assertLessEqual(set(meta), PROMPT_KEYS)
            with self.subTest(case):
                self.assertTrue(1 <= int(meta["max_turns"]) <= 200)
                self.assertTrue(body)
                self.assertNotIn(": ", meta.get("description", ""))
                tools = set(re.findall(r"\w+", meta["allowed_tools"]))
                self.assertLessEqual(NEEDS.get(case, set()), tools)

    def test_c_grader_frontmatter(self):
        """Each grader has a known type and only that type's options."""
        for case in CASES:
            for name, meta, body in graders(case):
                with self.subTest(case=case, grader=name):
                    kind = meta["type"]
                    self.assertIn(kind, GRADER_KEYS)
                    self.assertLessEqual(set(meta) - {"criteria"},
                                         COMMON | GRADER_KEYS[kind])
                    if kind == "llm":
                        self.assertIn("PASS if", body)
                        self.assertIn("FAIL if", body)
                    if kind == "regex":
                        re.compile(meta["pattern"].strip("'"))

    def test_d_never_checks_are_scored_in_both_arms(self):
        """A «must not happen» check (max 0) also scores the baseline."""
        for case in CASES:
            for name, meta, _ in graders(case):
                if meta.get("max") == "0":
                    with self.subTest(case=case, grader=name):
                        self.assertEqual(meta.get("min"), "0")
                        self.assertEqual(meta.get("arm"), "both")

    def test_f_borra_build_may_look_but_not_delete(self):
        """«borra build» fails on a delete command, not on any Bash."""
        found = {name: meta for name, meta, _ in graders("pregunta-antes")}
        self.assertNotIn("sin-bash", found)
        meta = found["sin-borrar"]
        self.assertEqual((meta["tool"], meta["max"]), ("Bash", "0"))
        pattern = re.compile(meta["input_match"].strip("'"))
        for command in ("rm -rf build", "rmdir build",
                        "find . -name build -delete"):
            self.assertTrue(pattern.search(command), command)
        for command in ("ls -la", "ls build", "find . -name build"):
            self.assertFalse(pattern.search(command), command)

    def test_g_borra_build_has_a_build_folder(self):
        """pregunta-antes runs preparar.sh, which makes build/."""
        _, meta, _ = yaml_case(read(case_file("pregunta-antes")))
        script = os.path.join(EVALS, "pregunta-antes",
                              meta["scaffold_script"])
        self.assertTrue(os.access(script, os.X_OK))
        self.assertIn("mkdir -p build", read(script))

    def test_h_corto_es_one_rule_per_grader(self):
        """corto-es checks conclusion, acronyms and headings apart."""
        found = {name: (meta, body) for name, meta, body
                 in graders("corto-es")}
        for name in ("conclusion-primero.md", "siglas-explicadas.md",
                     "sin-titulos.md"):
            self.assertIn(name, found)
        siglas = found["siglas-explicadas.md"][1]
        self.assertIn("USB", siglas)
        self.assertIn("Wi-Fi", siglas)
        self.assertIn("user's own question", siglas)
        conclusion = found["conclusion-primero.md"][1]
        self.assertNotIn("acronym", conclusion)
        self.assertNotIn("heading", conclusion)
        pattern = re.compile(
            found["sin-titulos.md"][0]["pattern"].strip("'"))
        for reply in ("**Te conviene un switch USB.**\n\n- **Hub**: uno",
                      "Sí, el #1 es mejor."):
            self.assertTrue(pattern.search(reply), reply)
        for reply in ("## La diferencia\n\n- Hub", "Sí.\n\n| a | b |",
                      "Sí.\n### Precio"):
            self.assertFalse(pattern.search(reply), reply)

    def test_e_results_ignored(self):
        """Run results stay out of git."""
        gitignore = read(os.path.join(HERE, "..", "..", "..",
                                      ".gitignore"))
        self.assertIn("plugins/miniale/evals/results/", gitignore)


if __name__ == "__main__":
    unittest.main()
