"""Tests for vault_health.py against a fixture vault with one planted defect per check.

Intent: the maintain-vault checker must report the 12 checks of the approved
plan, skip templates, hidden folders and symlinks, never print a secret, and
exit 1 under --strict only when errors exist.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "vault_health.py")
FIXTURE = os.path.join(HERE, "fixture-vault")
TEMPLATE = os.path.join(HERE, "..", "..", "..", "templates", "vault-v0.1")
TODAY = "2026-12-20"

# The only findings the fixture may produce: (check, path, count).
EXPECTED = {
    ("broken-link", "01-Work/02 Broken Link.md"): 2,
    ("missing-field", "01-Work/03 Missing Field.md"): 1,
    ("status-vocabulary", "01-Work/04 Prose Status.md"): 1,
    ("bad-date", "01-Work/05 Bad Date.md"): 1,
    ("unquoted-wikilink", "01-Work/06 Unquoted.md"): 1,
    ("superseded-without-link", "03-Decisions/2026-01-05 Old Choice.md"): 1,
    ("now-too-long", "NOW.md"): 1,
    ("backtick-path", "02-Knowledge/Backticks.md"): 1,
    ("orphan", "02-Knowledge/Orphan Note.md"): 1,
    ("stale-living", "02-Knowledge/Old Concept.md"): 1,
    ("inbox-aging", "00-Inbox/Old idea.md"): 1,
    ("secret", "02-Knowledge/Credentials.md"): 1,
}


def run(vault, *args):
    return subprocess.run([sys.executable, "-I", SCRIPT, vault, "--today", TODAY, *args],
                          capture_output=True, text=True)


class VaultHealthTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.vault = os.path.join(self.tmp, "vault")
        shutil.copytree(FIXTURE, self.vault)

    def report(self):
        path = os.path.join(self.tmp, "report.json")
        proc = run(self.vault, "--json", path)
        with open(path) as fh:
            return proc, json.load(fh)

    def test_one_finding_per_planted_defect_and_nothing_else(self):
        _, report = self.report()
        found = {}
        for f in report["findings"]:
            key = (f["check"], f["path"])
            found[key] = found.get(key, 0) + 1
        self.assertEqual(found, EXPECTED)
        self.assertEqual(len({c for c, _ in found}), 12)

    def test_score_counts_errors_warnings_and_notes(self):
        _, report = self.report()
        self.assertEqual(report["score"], {"errors": 9, "warnings": 4, "notes_checked": 21})
        self.assertEqual(report["by_check"]["broken-link"], 2)

    def test_secret_value_is_never_printed(self):
        proc, report = self.report()
        blob = proc.stdout + json.dumps(report)
        self.assertNotIn("Fixture-Pass-123", blob)
        secret = [f for f in report["findings"] if f["check"] == "secret"][0]
        self.assertIn("16 characters", secret["message"])

    def test_strict_exits_1_on_errors_and_0_without(self):
        self.assertEqual(run(self.vault, "--strict").returncode, 1)
        self.assertEqual(run(self.vault).returncode, 0)
        self.assertEqual(run(TEMPLATE, "--strict").returncode, 0)

    def test_json_without_path_writes_meta_health_json(self):
        run(self.vault, "--json")
        with open(os.path.join(self.vault, "99-Meta", "health.json")) as fh:
            self.assertEqual(json.load(fh)["score"]["errors"], 9)

    def test_symlinked_notes_and_folders_are_skipped(self):
        outside = os.path.join(self.tmp, "outside")
        os.mkdir(outside)
        with open(os.path.join(outside, "Bad.md"), "w") as fh:
            fh.write("# no frontmatter [[Nowhere]]\n")
        os.symlink(outside, os.path.join(self.vault, "01-Work", "linked-folder"))
        os.symlink(os.path.join(outside, "Bad.md"), os.path.join(self.vault, "01-Work", "Linked.md"))
        _, report = self.report()
        self.assertEqual(report["score"]["notes_checked"], 21)

    def test_unknown_vault_exits_2(self):
        self.assertEqual(run(os.path.join(self.tmp, "missing")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
