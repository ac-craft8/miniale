"""Check the intent skills: format, size and ac's own phrasings."""

import os
import re
import sys
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(HERE, "..", "skills")

# Words of ac (from his messages) each description must carry, so the
# model routes by itself without a keyword reader.
PHRASES = {
    "cambio": ["«aplica»", "«adelante»", "«implementa»", '"apply"',
               '"go ahead"', '"implement"', "«hazlo ya»", '"just do it"'],
    "bug": ["«no funciona»", "«sigue sin funcionar»", "«dejo de funcionar»",
            '"it doesn\'t work"', '"still not working"'],
    "evaluar": ["«evalua»", "«evalúa»", "«no edites»", '"evaluate"',
                '"don\'t edit"'],
    "idea": ["«me gustaria»", "«creo que»", "todo.md", '"I\'d like"',
             '"I think"'],
    "modo": ["«no edites»", "«aplica»", '"don\'t edit"', '"apply"'],
}

# Steps each body must keep (the part of ac's rules the skill carries).
STEPS = {
    "cambio": ["miniale:gold-rules", "CHANGELOG.md", "«¿estás listo?»",
               "1 o 2 preguntas fáciles", "Cambio chico: directo",
               "nunca `git add -A`", "Sin Co-Authored-By",
               "(pedido del usuario «cita»)",
               "qué quedó · qué falta · dónde verlo (sin códigos)"],
    "bug": ["Causa raíz antes que parche", "«¿estás listo?»",
            "superpowers:systematic-debugging", "solo ese error",
            "hazlo directo"],
    "evaluar": ["miniale:modo", "`lectura`", "número y de dónde sale",
                "miniale:investigador", "100 palabras"],
    "idea": ["No es orden", "`todo.md`", "Seguimos con"],
}

# The plugin must serve anyone: the person is «el usuario», not «ac».
WORD_AC = re.compile(r"\bac\b")

# Description plus when_to_use is cut at this length in the listing.
DESCRIPTION_MAX = 1536

# Small bodies: a skill is paid for each time it loads.
BODY_WORDS_MAX = 200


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


class SkillsTest(unittest.TestCase):
    """Cases for skills/<intent>/SKILL.md."""

    def test_a_format(self):
        """Name matches the folder; a description that fits the listing."""
        for name in PHRASES:
            with self.subTest(name):
                meta, body = split(read(os.path.join(SKILLS, name,
                                                     "SKILL.md")))
                self.assertEqual(meta.get("name"), name)
                size = (len(meta.get("description", ""))
                        + len(meta.get("when_to_use", "")))
                self.assertGreater(size, 0)
                self.assertLessEqual(size, DESCRIPTION_MAX)
                self.assertLessEqual(len(body.split()), BODY_WORDS_MAX)

    def test_b_phrasings_of_ac(self):
        """Each description quotes how ac really asks for it."""
        for name, phrases in PHRASES.items():
            meta, _ = split(read(os.path.join(SKILLS, name, "SKILL.md")))
            for phrase in phrases:
                with self.subTest(name=name, phrase=phrase):
                    self.assertIn(phrase, meta["description"])

    def test_c_steps(self):
        """Each body keeps the steps of ac's rules it is in charge of."""
        for name, steps in STEPS.items():
            _, body = split(read(os.path.join(SKILLS, name, "SKILL.md")))
            for step in steps:
                with self.subTest(name=name, step=step):
                    self.assertIn(step, body)

    def test_d_no_removed_files(self):
        """No skill points at the reader, reminder or old card."""
        for name in os.listdir(SKILLS):
            text = read(os.path.join(SKILLS, name, "SKILL.md"))
            for old in ("lector", "recordatorio", "tarjeta.md",
                        "session_start"):
                with self.subTest(name=name, old=old):
                    self.assertNotIn(old, text)

    def test_e_speak_of_the_user(self):
        """No skill names ac: the person is «el usuario»."""
        for name in os.listdir(SKILLS):
            text = read(os.path.join(SKILLS, name, "SKILL.md"))
            with self.subTest(name=name):
                self.assertIsNone(WORD_AC.search(text))


if __name__ == "__main__":
    unittest.main()
