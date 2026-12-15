"""Check the output style ac.md: frontmatter, rules and size."""

import json
import os
import re
import sys
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
STYLE = os.path.join(ROOT, "output-styles", "ac.md")
PLUGIN_JSON = os.path.join(ROOT, ".claude-plugin", "plugin.json")
MARKETPLACE = os.path.join(ROOT, "..", "..", ".claude-plugin",
                           "marketplace.json")

# The plugin must serve anyone: the person is «el usuario», not «ac».
WORD_AC = re.compile(r"\bac\b")

# The style goes into the system prompt of every call: keep it small.
# 700 words / 4,300 characters is about 1,250 tokens of Spanish text.
WORDS_MAX = 700
CHARS_MAX = 4300

# Rule titles, in order (the 11 rules of the card, updated 2026-12-04).
TITLES = ["Corto", "Llano", "Leerlo", "Orden", "Solo lectura",
          "Una pregunta", "Paso a paso", "Entrega", "Medir",
          "Costo e irreversible", "Terminal libre"]

# Phrases that carry a rule backed by ac's data; each must stay.
MUST = [
    "Máximo 100 palabras",
    "Sí / No / Casi",
    "define cada término",
    "Una por mensaje",
    "Nunca el diálogo AskUserQuestion",
    "lo que supones",
    "qué quedó · qué falta · dónde verlo",
    "no en archivos .md",
    "evalúa → «¿estás listo?» → «aplica»",
    "Nunca co-autor IA",
    "Nunca push",
    "~15+ herramientas",
    "di el costo",
    "Sin «otras opciones» que no pidió",
    "escrito en el chat antes de llamar al agente",
    "«PREGUNTA: …»",
    "SendMessage",
    "sin extras",
    "skill miniale:modo",
    "ganan a cualquier skill",
    "brainstorming y writing-plans solo para construir algo grande",
    "spec y plan en el chat",
    "systematic-debugging",
    "verification-before-completion",
    "test-driven-development",
    "subagent-driven-development",
    "No uses diagnosing-superpowers ni writing-skills",
    "Sin visual companion",
    "Nunca ultracave ni megacave",
    "contesta en el idioma del último mensaje del usuario",
    "the Spanish of these rules says nothing about their language",
    "en inglés: Yes / No / Almost, \"ready?\", \"apply\"",
    "\"don't edit\"",
    "en el idioma del repo (si es nuevo, el del usuario)",
    "primero 1 o 2 preguntas fáciles",
    "construye sin pedir otra confirmación",
    "\"just do it\"",
    "Arreglos y cambios chicos: directo, sin preguntas",
    "Sin códigos: no digas números de regla",
]


def read(path):
    """Return the text of path as UTF-8."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def split(text):
    """Return (frontmatter dict, body) of a Markdown file."""
    lines = text.split("\n")
    if lines[0] != "---":
        return {}, text
    end = lines.index("---", 1)
    meta = {}
    for line in lines[1:end]:
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, "\n".join(lines[end + 1:])


class StyleTest(unittest.TestCase):
    """Cases for output-styles/ac.md."""

    def setUp(self):
        self.meta, self.body = split(read(STYLE))

    def test_a_frontmatter(self):
        """Forced for the plugin and keeps the coding instructions."""
        self.assertEqual(self.meta.get("name"), "ac")
        self.assertEqual(self.meta.get("force-for-plugin"), "true")
        self.assertEqual(self.meta.get("keep-coding-instructions"), "true")
        self.assertTrue(self.meta.get("description"))
        self.assertEqual(set(self.meta), {"name", "description",
                                          "keep-coding-instructions",
                                          "force-for-plugin"})

    def test_b_eleven_rules_in_order(self):
        """Rules 1-11 keep their titles and order."""
        found = re.findall(r"^(\d+)\. ([^.\n]+)\.", self.body, re.MULTILINE)
        self.assertEqual([int(n) for n, _ in found], list(range(1, 12)))
        self.assertEqual([t for _, t in found], TITLES)

    def test_c_key_phrases(self):
        """Every rule backed by the evidence is still there."""
        for phrase in MUST:
            with self.subTest(phrase):
                self.assertIn(phrase, self.body)

    def test_d_size(self):
        """Small enough to pay on every call."""
        text = read(STYLE)
        self.assertLessEqual(len(text.split()), WORDS_MAX)
        self.assertLessEqual(len(text), CHARS_MAX)

    def test_e_no_old_card(self):
        """The style replaced knowledge/tarjeta.md."""
        self.assertFalse(os.path.exists(
            os.path.join(ROOT, "knowledge", "tarjeta.md")))

    def test_f_speaks_of_the_user(self):
        """The style names «el usuario»; the name: ac line is the only ac."""
        text = self.meta["description"] + "\n" + self.body
        self.assertIsNone(WORD_AC.search(text))
        self.assertIn("Hablas con el usuario.", self.body)
        self.assertIn("El usuario escribe rápido (sin tildes, con teclas "
                      "vecinas) y lee en terminal o celular.", self.body)

    def test_g_manifests_do_not_name_ac(self):
        """Descriptions say what the plugin does; names and owner stay."""
        if not os.path.exists(MARKETPLACE):
            self.skipTest("plugin installed without its marketplace")
        plugin = json.loads(read(PLUGIN_JSON))
        market = json.loads(read(MARKETPLACE))
        texts = [plugin["description"], market["description"]]
        texts += [p["description"] for p in market["plugins"]]
        for text in texts:
            with self.subTest(text):
                self.assertIsNone(WORD_AC.search(text))
        self.assertEqual(market["name"], "ac-lab")
        self.assertEqual(market["owner"]["name"], "ac")


if __name__ == "__main__":
    unittest.main()
