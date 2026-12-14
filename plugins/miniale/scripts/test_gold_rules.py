"""Check the gold-rules layers and the skill that loads them."""

import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
GOLD = os.path.join(ROOT, "knowledge", "gold-rules")
SKILL = os.path.join(ROOT, "skills", "gold-rules", "SKILL.md")
LAYERS = {"A": "capa_a.md", "B": "capa_b.md", "C": "capa_c.md"}

# A rule line: "- B26 (oro 26): text" or "- A-E4 (oro E4): text".
RULE_RX = re.compile(r"^- ([ABC])(-?\w+) \(oro (\w+)\): (\S.*)$",
                     re.MULTILINE)

# Every rule of the source: validation 1-31 and editing E1-E13.
ALL = [str(n) for n in range(1, 32)] + ["E%d" % n for n in range(1, 14)]

# Layers approved by ac on 2026-12-03 (option a); change only with ac.
EXPECTED = {
    "A": "E1 E2 E3 E4 E6 E7 E11 E13",
    "B": "1 2 3 4 6 10 11 12 13 14 15 16 17 18 21 23 25 26 27 28 29 30 31"
         " E8 E9 E12",
    "C": "Goal 5 7 8 9 19 20 22 24 E5 E10",
}

# Description plus when_to_use is cut at this length in the listing.
DESCRIPTION_MAX = 1536


def read(path):
    """Return the text of path as UTF-8."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def layer_rules(letter):
    """Return (id, source number, text) for each rule line of a layer."""
    found = []
    for prefix, rest, source, text in RULE_RX.findall(
            read(os.path.join(GOLD, LAYERS[letter]))):
        found.append((prefix + rest, source, text))
        if prefix != letter:
            raise AssertionError("%s%s in layer %s" % (prefix, rest, letter))
    return found


def frontmatter(text):
    """Return the key: value pairs of the YAML frontmatter of text."""
    lines = text.split("\n")
    if lines[0] != "---":
        return {}
    end = lines.index("---", 1)
    pairs = {}
    for line in lines[1:end]:
        key, _, value = line.partition(":")
        pairs[key.strip()] = value.strip()
    return pairs


class GoldRulesTest(unittest.TestCase):
    """Cases for knowledge/gold-rules and skills/gold-rules."""

    def test_a_files_exist(self):
        """The README and one file per layer exist and are not empty."""
        for name in ["README.md"] + list(LAYERS.values()):
            with self.subTest(name):
                self.assertTrue(read(os.path.join(GOLD, name)).strip())

    def test_b_each_rule_in_exactly_one_layer(self):
        """Rules 1-31 and E1-E13 each appear once, in one layer only."""
        seen = []
        for letter in LAYERS:
            seen += [source for _, source, _ in layer_rules(letter)]
        for rule in ALL:
            with self.subTest(rule):
                self.assertEqual(seen.count(rule), 1)
        self.assertEqual(sorted(set(seen) - set(ALL)), ["Goal"])

    def test_c_layers_as_approved(self):
        """Each layer holds exactly the rules ac approved for it."""
        for letter, rules in EXPECTED.items():
            with self.subTest(letter):
                got = [source for _, source, _ in layer_rules(letter)]
                self.assertEqual(sorted(got), sorted(rules.split()))

    def test_d_ids_keep_the_source_number(self):
        """An id is the layer plus the source number: B26, A-E4, C-E5."""
        for letter in LAYERS:
            for rule_id, source, text in layer_rules(letter):
                with self.subTest(rule_id):
                    if source == "Goal":
                        self.assertEqual(rule_id, "C-Meta")
                    elif source.startswith("E"):
                        self.assertEqual(rule_id, letter + "-" + source)
                    else:
                        self.assertEqual(rule_id, letter + source)
                    self.assertTrue(text.strip())

    def test_e_extra_from_ac(self):
        """CHANGELOG and no-secrets are in A; API-use note is under B26."""
        layer_a = " ".join(read(os.path.join(GOLD, "capa_a.md")).split())
        self.assertIn("- A-CL (ac 2026-12-03): Always keep a CHANGELOG",
                      layer_a)
        self.assertIn("- A-CF (ac 2026-12-11): Never share confidential "
                      "info: keys, passwords, tokens and personal data "
                      "never go to git or the web; they live in .env "
                      "(git-ignored)", layer_a)
        layer_b = read(os.path.join(GOLD, "capa_b.md"))
        b26 = layer_b.index("- B26 (oro 26)")
        self.assertIn("how much each one is used",
                      layer_b[b26:layer_b.index("- B27", b26)])

    def test_f_skill_format(self):
        """SKILL.md starts with frontmatter: name, a short description."""
        text = read(SKILL)
        meta = frontmatter(text)
        self.assertEqual(meta.get("name"), "gold-rules")
        self.assertTrue(meta.get("description"))
        size = len(meta["description"]) + len(meta.get("when_to_use", ""))
        self.assertLessEqual(size, DESCRIPTION_MAX)
        self.assertLess(len(text.splitlines()), 500)

    def test_g_skill_loads_each_layer(self):
        """The skill names every layer file, and C only for blimsey."""
        text = read(SKILL)
        for name in LAYERS.values():
            with self.subTest(name):
                self.assertIn(
                    "${CLAUDE_PLUGIN_ROOT}/knowledge/gold-rules/" + name,
                    text)
        step_c = [line for line in text.splitlines()
                  if line.startswith("3.")]
        self.assertEqual(len(step_c), 1)
        self.assertIn("blimsey", step_c[0])

    def test_h_layer_c_not_loaded_by_hooks(self):
        """No hook or hook script reads layer C (it is blimsey only)."""
        path = os.path.join(ROOT, "hooks", "hooks.json")
        if os.path.exists(path):
            hooks = json.dumps(json.loads(read(path)))
            self.assertNotIn("gold-rules", hooks)
        for name in os.listdir(HERE):
            if name.endswith(".py") and not name.startswith("test_"):
                with self.subTest(name):
                    self.assertNotIn("capa_c",
                                     read(os.path.join(HERE, name)))

    def test_i_skill_speaks_of_the_user(self):
        """The skill says «el usuario» and reports in plain words."""
        self.assertIsNone(re.search(r"\bac\b", read(SKILL)))
        self.assertIn("lo que el usuario pidió", read(SKILL))
        self.assertIn("en palabras llanas", read(SKILL))
        self.assertNotIn("con el número de la regla", read(SKILL))


if __name__ == "__main__":
    unittest.main()
