"""Check that miniale installs with one command and has a license."""

import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
REPO = os.path.join(ROOT, "..", "..")

# The one command the README gives to a new user.
ONE_COMMAND = ("claude plugin install miniale"
               " --marketplace ac-craft8/miniale --scope user")


def read(path):
    """Return the text of path as UTF-8."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def load(path):
    """Return the JSON document stored in path."""
    return json.loads(read(path))


class InstallTest(unittest.TestCase):
    """Cases for LICENSE, the manifests and the install steps."""

    def setUp(self):
        self.plugin = load(os.path.join(ROOT, ".claude-plugin",
                                        "plugin.json"))
        self.market = load(os.path.join(REPO, ".claude-plugin",
                                        "marketplace.json"))
        self.readme = read(os.path.join(REPO, "README.md"))

    def test_a_license(self):
        """The repo carries the MIT license and the plugin names it."""
        text = read(os.path.join(REPO, "LICENSE"))
        self.assertTrue(text.startswith("MIT License"))
        self.assertIn("Permission is hereby granted, free of charge", text)
        self.assertEqual(self.plugin.get("license"), "MIT")

    def test_b_dependencies_come_along(self):
        """Every dependency is in the marketplace, pinned by sha."""
        entries = {p["name"]: p for p in self.market["plugins"]}
        self.assertIn("miniale", entries)
        for name in self.plugin["dependencies"]:
            with self.subTest(name):
                source = entries[name]["source"]
                self.assertRegex(source["sha"], r"^[0-9a-f]{40}$")
                # A "github" source is cloned over SSH with no HTTPS
                # retry: it fails on a machine without a GitHub key.
                self.assertNotEqual(source["source"], "github")
                self.assertTrue(source["url"].startswith("https://"))

    def test_c_readme_one_command(self):
        """The README installs with one command and asks for no access."""
        spanish = read(os.path.join(REPO, "README.es.md"))
        self.assertIn(ONE_COMMAND, self.readme)
        self.assertIn(ONE_COMMAND, spanish)
        self.assertIn("(README.es.md)", self.readme)
        self.assertIn("(README.md)", spanish)
        self.assertNotIn("repo privada", spanish)
        self.assertNotIn("repo privada", self.readme)
        self.assertNotIn("Plugin privado", self.readme)
        self.assertNotIn("privado", self.market["description"])


if __name__ == "__main__":
    unittest.main()
