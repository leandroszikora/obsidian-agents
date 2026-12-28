"""Tests that each subagent's Antigravity and Claude Code definitions stay in step.

Antigravity loads agents/<name>.md and refuses to start an agent whose tools
list has a name it does not know. Claude Code loads agents/claude/<name>.md.
Everything except the tools line must match, or one program silently keeps
old instructions.
"""
import json
import os
import re
import unittest

AGENTS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ROOT = os.path.dirname(AGENTS)
CLAUDE = os.path.join(AGENTS, "claude")

# Antigravity offers no listing or search tool under these names; agents list
# and search through run_command. An added name must first start in `agy`.
ANTIGRAVITY_TOOLS = {"read_file", "edit_file", "write_file", "run_command"}
CLAUDE_READ_ONLY = {"Read", "Grep", "Glob"}


def definitions(folder):
    return sorted(f for f in os.listdir(folder) if f.endswith(".md"))


def split_tools(folder, name):
    """Return (set of tools, the file's text without its tools line)."""
    with open(os.path.join(folder, name), encoding="utf-8") as fh:
        text = fh.read()
    match = re.search(r"^tools: \[(.*)\]\n", text, re.M)
    if not match:
        raise AssertionError("%s has no tools list" % name)
    tools = {t.strip() for t in match.group(1).split(",")}
    return tools, text[:match.start()] + text[match.end():]


class AgentCopiesTest(unittest.TestCase):
    def test_every_agent_has_both_definitions(self):
        self.assertTrue(definitions(AGENTS))
        self.assertEqual(definitions(AGENTS), definitions(CLAUDE))

    def test_only_the_tools_line_differs(self):
        for name in definitions(AGENTS):
            with self.subTest(agent=name):
                self.assertEqual(split_tools(AGENTS, name)[1], split_tools(CLAUDE, name)[1])

    def test_antigravity_tools_are_names_it_starts_with(self):
        for name in definitions(AGENTS):
            with self.subTest(agent=name):
                self.assertLessEqual(split_tools(AGENTS, name)[0], ANTIGRAVITY_TOOLS)

    def test_claude_status_reporter_cannot_write(self):
        self.assertEqual(split_tools(CLAUDE, "status-reporter.md")[0], CLAUDE_READ_ONLY)

    def test_claude_plugin_loads_every_claude_definition(self):
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            listed = json.load(fh)["agents"]
        self.assertEqual(sorted(listed), ["./agents/claude/" + n for n in definitions(CLAUDE)])


if __name__ == "__main__":
    unittest.main()
