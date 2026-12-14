"""Check the agents and that every miniale:<name> mention exists."""

import os
import re
import sys
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
AGENTS = os.path.join(ROOT, "agents")
SKILLS = os.path.join(ROOT, "skills")

# Frontmatter fields a plugin agent may use (permissionMode, hooks and
# mcpServers are ignored for plugin agents, so they are not allowed).
FIELDS = {"name", "description", "model", "effort", "maxTurns", "tools",
          "disallowedTools", "skills", "memory", "background", "isolation",
          "color"}

EXPECTED = {
    "investigador": {"model": "haiku", "effort": "low",
                     "tools": {"Read", "Grep", "Glob", "WebFetch",
                               "WebSearch"}},
    "obrero": {"model": "sonnet",
               "tools": {"Read", "Grep", "Glob", "Edit", "Write", "Bash",
                         "Skill"}},
    "revisor": {"model": "sonnet",
                "tools": {"Read", "Grep", "Glob", "Bash", "Skill"}},
}
WRITE_TOOLS = {"Edit", "Write", "NotebookEdit"}

MENTION = re.compile(r"miniale:([a-z][a-z0-9-]*)")

# The plugin must serve anyone: the person is «el usuario», not «ac».
WORD_AC = re.compile(r"\bac\b")


def read(path):
    """Return the text of path as UTF-8."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def split(text):
    """Return (frontmatter dict, body); list values become sets."""
    lines = text.split("\n")
    end = lines.index("---", 1)
    meta, key = {}, None
    for line in lines[1:end]:
        if line.startswith("  - ") and key:
            meta[key] = set(meta[key] or set()) | {line[4:].strip()}
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        meta[key] = value.strip()
    if "tools" in meta and isinstance(meta["tools"], str):
        meta["tools"] = {t.strip() for t in meta["tools"].split(",")}
    return meta, "\n".join(lines[end + 1:])


def plugin_texts():
    """Yield (path, text) of the style, every skill and every agent."""
    yield "ac.md", read(os.path.join(ROOT, "output-styles", "ac.md"))
    for name in sorted(os.listdir(SKILLS)):
        path = os.path.join(SKILLS, name, "SKILL.md")
        yield path, read(path)
    for name in sorted(os.listdir(AGENTS)):
        yield name, read(os.path.join(AGENTS, name))


class AgentsTest(unittest.TestCase):
    """Cases for agents/*.md and cross references."""

    def test_a_exactly_three(self):
        """investigador, obrero and revisor, one file each."""
        self.assertEqual(sorted(os.listdir(AGENTS)),
                         sorted(n + ".md" for n in EXPECTED))

    def test_b_frontmatter(self):
        """Known fields only, the agreed model and tools."""
        for name, want in EXPECTED.items():
            meta, _ = split(read(os.path.join(AGENTS, name + ".md")))
            with self.subTest(name):
                self.assertEqual(meta["name"], name)
                self.assertTrue(meta["description"])
                self.assertLessEqual(set(meta), FIELDS)
                for key, value in want.items():
                    self.assertEqual(meta[key], value)

    def test_c_read_only_agents(self):
        """investigador and revisor cannot write files."""
        for name in ("investigador", "revisor"):
            meta, _ = split(read(os.path.join(AGENTS, name + ".md")))
            with self.subTest(name):
                self.assertFalse(meta["tools"] & WRITE_TOOLS)
        self.assertNotIn("Bash", split(read(os.path.join(
            AGENTS, "investigador.md")))[0]["tools"])

    def test_d_report_and_question(self):
        """Each ends with a short report and the PREGUNTA form."""
        for name in EXPECTED:
            _, body = split(read(os.path.join(AGENTS, name + ".md")))
            with self.subTest(name):
                self.assertIn("150 palabras o menos", body)
                self.assertIn("el idioma del encargo", body)
                self.assertIn("PREGUNTA: una pregunta llana\na) ", body)
                self.assertIn("\nb) ", body)

    def test_e_worker_rules(self):
        """obrero: order first, gold rules, CHANGELOG, no push, no AI."""
        meta, body = split(read(os.path.join(AGENTS, "obrero.md")))
        self.assertEqual(meta["skills"], {"miniale:gold-rules"})
        for phrase in ("«aplica»", '"apply"', "Gold Rules", "CHANGELOG.md",
                       "Nunca push", "Nunca Co-Authored-By",
                       "nunca `git add -A`",
                       "(pedido del usuario «cita»)"):
            with self.subTest(phrase):
                self.assertIn(phrase, body)

    def test_f_mentions_exist(self):
        """Every miniale:<name> in the plugin is a skill or an agent."""
        known = set(os.listdir(SKILLS)) | {
            n[:-3] for n in os.listdir(AGENTS)}
        for path, text in plugin_texts():
            for name in MENTION.findall(text):
                with self.subTest(path=path, name=name):
                    self.assertIn(name, known)

    def test_g_speak_of_the_user(self):
        """No agent names ac: the person is «el usuario»."""
        for name in EXPECTED:
            text = read(os.path.join(AGENTS, name + ".md"))
            with self.subTest(name):
                self.assertIsNone(WORD_AC.search(text))
                self.assertIn("decisión del usuario", text)


if __name__ == "__main__":
    unittest.main()
