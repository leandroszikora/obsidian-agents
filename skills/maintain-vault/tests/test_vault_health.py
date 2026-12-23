"""Tests for vault_health.py against a fixture vault with one planted defect per check.

Intent: the maintain-vault checker must report the 12 checks of the approved
plan, skip templates, hidden folders and symlinks, never print a secret,
exit 1 under --strict only when errors exist, and under --note write
99-Meta/Health.md with a generator marker while refusing to overwrite a note
without it (OBA-7 part 5).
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

    def test_note_writes_health_md_with_marker_score_groups_and_wikilinks(self):
        proc = run(self.vault, "--note")
        self.assertEqual(proc.returncode, 0)
        health_path = os.path.join(self.vault, "99-Meta", "Health.md")
        with open(health_path, encoding="utf-8") as fh:
            content = fh.read()
        self.assertIn("<!-- generated-by: vault-health -->", content)
        self.assertIn("| Errors | 9 |", content)
        self.assertIn("| Warnings | 4 |", content)
        self.assertIn("| Notes checked | 21 |", content)
        self.assertIn("## Errors", content)
        self.assertIn("## Warnings", content)
        self.assertIn("### `broken-link` (2)", content)
        self.assertIn("### `orphan` (1)", content)
        self.assertIn("[[01-Work/02 Broken Link]]", content)
        self.assertIn("[[02-Knowledge/Orphan Note]]", content)
        self.assertNotIn("Fixture-Pass-123", content)

    def test_note_overwrite_succeeds_with_marker_and_keeps_findings_stable(self):
        first = run(self.vault, "--note")
        self.assertEqual(first.returncode, 0)
        second = run(self.vault, "--note")
        self.assertEqual(second.returncode, 0)
        _, report = self.report()
        self.assertEqual(report["score"], {"errors": 9, "warnings": 4, "notes_checked": 21})
        found = {}
        for f in report["findings"]:
            key = (f["check"], f["path"])
            found[key] = found.get(key, 0) + 1
        self.assertEqual(found, EXPECTED)

    def test_note_refuses_to_overwrite_file_without_generator_marker(self):
        health_path = os.path.join(self.vault, "99-Meta", "Health.md")
        handwritten = "# My manual health notes\n\nDo not clobber.\n"
        with open(health_path, "w", encoding="utf-8") as fh:
            fh.write(handwritten)
        proc = run(self.vault, "--note")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("refusing to overwrite", proc.stderr)
        with open(health_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), handwritten)

    def test_template_health_view_embeds_note_and_base_and_refreshes_cleanly(self):
        copy = os.path.join(self.tmp, "template-copy")
        shutil.copytree(TEMPLATE, copy)
        view_path = os.path.join(copy, "99-Meta", "Health View.md")
        with open(view_path, encoding="utf-8") as fh:
            view = fh.read()
        self.assertIn("![[99-Meta/Health]]", view)
        self.assertIn("![[99-Meta/Bases/Hygiene.base]]", view)
        proc = run(copy, "--note", "--strict")
        self.assertEqual(proc.returncode, 0)
        with open(os.path.join(copy, "99-Meta", "Health.md"), encoding="utf-8") as fh:
            content = fh.read()
        self.assertIn("| Errors | 0 |", content)
        self.assertIn("| Warnings | 0 |", content)


MAPPED = os.path.join(HERE, "fixture-vault-mapped")
# Every finding the mapped fixture may produce, as (check, path, line, message).
# The vault writes tipo/estado/actualizado and Spanish work statuses, declared in
# 99-Meta/obsidian-agents.json; only the planted defects may be reported.
MAPPED_EXPECTED = {
    ("broken-link", "PROJECT.md", 14, "broken wikilink [[Falta]]"),
    ("broken-link", "PROJECT.md", 17, "broken wikilink [[otro/Perdida]]"),
    ("missing-field", "01-Backlog/05 Sin Estado.md", None,
     "missing frontmatter field 'estado'"),
    ("status-vocabulary", "01-Backlog/03 Estado Raro.md", 3,
     "estado 'pausado' is not allowed for tipo 'tarea'"),
    ("bad-date", "01-Backlog/04 Sin Fecha.md", 4,
     "actualizado '18/12/2026' is not a valid YYYY-MM-DD date"),
    ("status-vocabulary", "03-Decisiones/2026-12-02 Obsoleta.md", 3,
     "estado 'obsoleta' is not allowed for tipo 'decision'"),
}


class MappedFixture(unittest.TestCase):
    """A fresh copy of the mapped fixture vault per test."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.vault = os.path.join(self.tmp, "vault")
        shutil.copytree(MAPPED, self.vault)

    def findings(self):
        path = os.path.join(self.tmp, "report.json")
        proc = run(self.vault, "--json", path)
        with open(path) as fh:
            report = json.load(fh)
        return proc, {(f["check"], f["path"], f["line"], f["message"])
                      for f in report["findings"]}


class MappedVaultTest(MappedFixture):
    """Intent: a vault that names its properties in its own language through
    99-Meta/obsidian-agents.json, writes table aliases as [[note\\|alias]] and
    links into a gitignored local-only folder gets no false errors (OBA-21).
    """

    def test_mapped_keys_aliases_and_ignored_links_leave_only_planted_defects(self):
        proc, found = self.findings()
        self.assertEqual(found, MAPPED_EXPECTED)
        self.assertEqual(proc.stderr, "")

    def test_without_the_mapping_the_standard_keys_are_required(self):
        os.remove(os.path.join(self.vault, "99-Meta", "obsidian-agents.json"))
        _, found = self.findings()
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'type'"), found)
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'updated'"), found)

    def test_links_into_a_folder_no_longer_gitignored_are_broken(self):
        os.remove(os.path.join(self.vault, ".gitignore"))
        _, found = self.findings()
        broken = {f[3] for f in found if f[0] == "broken-link"}
        self.assertEqual(broken, {
            "broken wikilink [[Falta]]",
            "broken wikilink [[otro/Perdida]]",
            "broken wikilink [[privado/Clientes]]",
            "broken wikilink [[privado/notas/Acta.md]]",
        })

    def test_an_invalid_mapping_warns_and_falls_back_to_standard_keys(self):
        with open(os.path.join(self.vault, "99-Meta", "obsidian-agents.json"), "w") as fh:
            fh.write('{"type_key": ""}')
        proc, found = self.findings()
        self.assertIn("warning: 99-Meta/obsidian-agents.json key 'type_key' must be a "
                      "non-empty string; using standard property names", proc.stderr)
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'type'"), found)


class MappedStatusesAndTemplatesTest(MappedFixture):
    """Intent: a mapped vault's own statuses for non-work types (a decision's
    vigente) pass, and its template folder, named in Obsidian's Templates
    settings or the mapping, is not audited, so following its own conventions
    leaves no errors (OBA-27).
    """

    def config(self):
        path = os.path.join(self.vault, "99-Meta", "obsidian-agents.json")
        with open(path, encoding="utf-8") as fh:
            return path, json.load(fh)

    def write_config(self, **changes):
        path, raw = self.config()
        raw.update(changes)
        for key in [k for k, v in changes.items() if v is None]:
            del raw[key]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(raw, fh)

    def test_without_statuses_the_vault_words_for_decisions_are_flagged(self):
        self.write_config(statuses=None)
        _, found = self.findings()
        self.assertIn(("status-vocabulary", "03-Decisiones/2026-12-01 Vigente.md", 3,
                       "estado 'vigente' is not allowed for tipo 'decision'"), found)

    def test_statuses_replace_the_standard_ones_for_that_type(self):
        path = os.path.join(self.vault, "03-Decisiones", "2026-12-01 Vigente.md")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace("estado: vigente", "estado: active"))
        _, found = self.findings()
        self.assertIn(("status-vocabulary", "03-Decisiones/2026-12-01 Vigente.md", 3,
                       "estado 'active' is not allowed for tipo 'decision'"), found)

    def test_template_placeholders_are_audited_without_a_templates_folder(self):
        os.remove(os.path.join(self.vault, ".obsidian", "templates.json"))
        _, found = self.findings()
        self.assertIn(("missing-field", "99-Meta/Plantillas/Decisión.md", None,
                       "missing frontmatter field 'actualizado'"), found)

    def test_templates_folder_key_skips_the_folder_like_obsidian_settings(self):
        os.remove(os.path.join(self.vault, ".obsidian", "templates.json"))
        self.write_config(templates_folder="99-Meta/Plantillas/")
        proc, found = self.findings()
        self.assertEqual(found, MAPPED_EXPECTED)
        self.assertEqual(proc.stderr, "")

    def test_links_into_the_skipped_template_folder_still_resolve(self):
        with open(os.path.join(self.vault, "PROJECT.md"), "a", encoding="utf-8") as fh:
            fh.write("Template: [[99-Meta/Plantillas/Decisión]].\n")
        _, found = self.findings()
        self.assertEqual(found, MAPPED_EXPECTED)

    def test_a_templates_folder_outside_the_vault_is_refused(self):
        self.write_config(templates_folder="../Plantillas")
        proc, _ = self.findings()
        self.assertIn("key 'templates_folder' must name a folder inside the vault",
                      proc.stderr)

    def test_invalid_statuses_warn_and_fall_back(self):
        self.write_config(statuses={"decision": "vigente"})
        proc, found = self.findings()
        self.assertIn("key 'statuses' must map each type to a non-empty list of strings",
                      proc.stderr)
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'type'"), found)


if __name__ == "__main__":
    unittest.main()
