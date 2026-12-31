"""Tests for vault_health.py against shared case folders with expected findings.

Intent: the maintain-vault checker must report the 12 checks of the approved
plan, skip templates, hidden folders and symlinks, never print a secret,
exit 1 under --strict only when errors exist, under --note write
99-Meta/Health.md with a generator marker while refusing to overwrite a note
without it (OBA-7 part 5), and match every shared case folder under cases/ so
a second implementation can run the same suite.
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
CASES_DIR = os.path.join(HERE, "cases")
FIXTURE = os.path.join(CASES_DIR, "all-checks", "vault")
TEMPLATE = os.path.join(HERE, "..", "..", "..", "templates", "vault-v1.0")
TODAY = "2026-12-20"

# The only findings the all-checks fixture may produce: (check, path, count).
EXPECTED = {
    ("broken-link", "01-Work/02 Broken Link.md"): 2,
    ("missing-field", "01-Work/03 Missing Field.md"): 1,
    ("status-vocabulary", "01-Work/04 Prose Status.md"): 1,
    ("bad-date", "01-Work/05 Bad Date.md"): 1,
    ("unquoted-wikilink", "01-Work/06 Unquoted.md"): 1,
    ("superseded-without-link", "03-Decisions/2026-01-05 Old Choice.md"): 1,
    ("now-too-long", "NOW.md"): 1,
    ("backtick-path", "02-Knowledge/Backticks.md"): 2,
    ("orphan", "02-Knowledge/Orphan Note.md"): 1,
    ("stale-living", "02-Knowledge/Old Concept.md"): 1,
    ("inbox-aging", "00-Inbox/Old idea.md"): 1,
    ("secret", "02-Knowledge/Credentials.md"): 1,
}


def run(vault, *args, today=TODAY):
    return subprocess.run([sys.executable, "-I", SCRIPT, vault, "--today", today, *args],
                          capture_output=True, text=True)


def load_case(name):
    case_dir = os.path.join(CASES_DIR, name)
    vault = os.path.join(case_dir, "vault")
    with open(os.path.join(case_dir, "expected.json"), encoding="utf-8") as fh:
        expected = json.load(fh)
    return vault, expected


class SharedCasesTest(unittest.TestCase):
    """Intent: every folder under tests/cases/ is a self-contained vault plus
    expected.json that matches vault_health.py exactly, so a second
    implementation can run the same cases.
    """

    def test_every_shared_case_matches_expected_json(self):
        names = sorted(
            entry for entry in os.listdir(CASES_DIR)
            if os.path.isdir(os.path.join(CASES_DIR, entry))
        )
        self.assertGreaterEqual(len(names), 30)
        with tempfile.TemporaryDirectory() as tmp:
            for name in names:
                with self.subTest(case=name):
                    vault, expected = load_case(name)
                    self.assertTrue(os.path.isdir(vault))
                    out = os.path.join(tmp, f"{name}.json")
                    proc = run(vault, "--json", out, today=expected["as_of"])
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    if "stderr_contains" in expected:
                        self.assertIn(expected["stderr_contains"], proc.stderr)
                    else:
                        self.assertEqual(proc.stderr, "")
                    with open(out, encoding="utf-8") as fh:
                        report = json.load(fh)
                    self.assertEqual(report["score"], expected["score"])
                    self.assertEqual(report["findings"], expected["findings"])


class VaultHealthTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.vault = os.path.join(self.tmp, "vault")
        shutil.copytree(FIXTURE, self.vault)

    def report(self):
        path = os.path.join(self.tmp, "report.json")
        proc = run(self.vault, "--json", path)
        with open(path, encoding="utf-8") as fh:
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
        self.assertEqual(report["score"], {"errors": 9, "warnings": 5, "notes_checked": 21})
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
        with open(os.path.join(self.vault, "99-Meta", "health.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["score"]["errors"], 9)

    def test_symlinked_notes_and_folders_are_skipped(self):
        outside = os.path.join(self.tmp, "outside")
        os.mkdir(outside)
        with open(os.path.join(outside, "Bad.md"), "w", encoding="utf-8") as fh:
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
        self.assertIn("| Warnings | 5 |", content)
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
        self.assertEqual(report["score"], {"errors": 9, "warnings": 5, "notes_checked": 21})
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

    def test_a_refused_note_leaves_the_json_report_unchanged(self):
        meta = os.path.join(self.vault, "99-Meta")
        kept = {"health.json": '{"score": {"errors": 0}}\n',
                "Health.md": "# Written by this vault's own checker\n"}
        for name, text in kept.items():
            with open(os.path.join(meta, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        proc = run(self.vault, "--json", "--note")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("refusing to overwrite", proc.stderr)
        self.assertIn("[error] broken-link (2)", proc.stdout)
        for name, text in kept.items():
            with open(os.path.join(meta, name), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), text)

    def test_a_refused_note_creates_no_json_report(self):
        meta = os.path.join(self.vault, "99-Meta")
        os.symlink(os.path.join(self.vault, "NOW.md"), os.path.join(meta, "Health.md"))
        before = sorted(os.listdir(meta))
        proc = run(self.vault, "--json", "--note")
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(sorted(os.listdir(meta)), before)

    def test_json_and_note_together_write_the_same_score(self):
        self.assertEqual(run(self.vault, "--json", "--note").returncode, 0)
        meta = os.path.join(self.vault, "99-Meta")
        with open(os.path.join(meta, "health.json"), encoding="utf-8") as fh:
            score = json.load(fh)["score"]
        with open(os.path.join(meta, "Health.md"), encoding="utf-8") as fh:
            self.assertIn("| Errors | %d |" % score["errors"], fh.read())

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


# Every finding the mapped-vault case may produce, as (check, path, line, message).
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


class CaseRunnerTest(unittest.TestCase):
    """Runs a shared case folder under tests/cases/ and returns its findings."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def run_case(self, name):
        vault, expected = load_case(name)
        path = os.path.join(self.tmp, f"{name}.json")
        proc = run(vault, "--json", path, today=expected["as_of"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with open(path, encoding="utf-8") as fh:
            report = json.load(fh)
        self.assertEqual(report["score"], expected["score"])
        self.assertEqual(report["findings"], expected["findings"])
        found = {(f["check"], f["path"], f["line"], f["message"])
                 for f in report["findings"]}
        return proc, found


class MappedVaultTest(CaseRunnerTest):
    """Intent: a vault that names its properties in its own language through
    99-Meta/obsidian-agents.json, writes table aliases as [[note\\|alias]] and
    links into a gitignored local-only folder gets no false errors (OBA-21).
    """

    def test_mapped_keys_aliases_and_ignored_links_leave_only_planted_defects(self):
        proc, found = self.run_case("mapped-vault")
        self.assertEqual(found, MAPPED_EXPECTED)
        self.assertEqual(proc.stderr, "")

    def test_without_the_mapping_the_standard_keys_are_required(self):
        _, found = self.run_case("mapped-without-config")
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'type'"), found)
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'updated'"), found)

    def test_links_into_a_folder_no_longer_gitignored_are_broken(self):
        _, found = self.run_case("mapped-without-gitignore")
        broken = {f[3] for f in found if f[0] == "broken-link"}
        self.assertEqual(broken, {
            "broken wikilink [[Falta]]",
            "broken wikilink [[otro/Perdida]]",
            "broken wikilink [[privado/Clientes]]",
            "broken wikilink [[privado/notas/Acta.md]]",
        })

    def test_an_invalid_mapping_warns_and_falls_back_to_standard_keys(self):
        proc, found = self.run_case("mapped-invalid-config")
        self.assertIn("warning: 99-Meta/obsidian-agents.json key 'type_key' must be a "
                      "non-empty string; using standard property names", proc.stderr)
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'type'"), found)


class MappedStatusesAndTemplatesTest(CaseRunnerTest):
    """Intent: a mapped vault's own statuses for non-work types (a decision's
    vigente) pass, and its template folder, named in Obsidian's Templates
    settings or the mapping, is not audited, so following its own conventions
    leaves no errors (OBA-27).
    """

    def test_without_statuses_the_vault_words_for_decisions_are_flagged(self):
        _, found = self.run_case("mapped-without-statuses")
        self.assertIn(("status-vocabulary", "03-Decisiones/2026-12-01 Vigente.md", 3,
                       "estado 'vigente' is not allowed for tipo 'decision'"), found)

    def test_statuses_replace_the_standard_ones_for_that_type(self):
        _, found = self.run_case("mapped-statuses-replace-standard")
        self.assertIn(("status-vocabulary", "03-Decisiones/2026-12-01 Vigente.md", 3,
                       "estado 'active' is not allowed for tipo 'decision'"), found)

    def test_template_placeholders_are_audited_without_a_templates_folder(self):
        _, found = self.run_case("mapped-without-templates-setting")
        self.assertIn(("missing-field", "99-Meta/Plantillas/Decisión.md", None,
                       "missing frontmatter field 'actualizado'"), found)

    def test_templates_folder_key_skips_the_folder_like_obsidian_settings(self):
        proc, found = self.run_case("mapped-templates-folder-key")
        self.assertEqual(found, set())
        self.assertEqual(proc.stderr, "")

    def test_links_into_the_skipped_template_folder_still_resolve(self):
        _, found = self.run_case("mapped-link-to-template")
        self.assertEqual(found, set())

    def test_a_templates_folder_outside_the_vault_is_refused(self):
        proc, _ = self.run_case("mapped-templates-folder-outside")
        self.assertIn("key 'templates_folder' must name a folder inside the vault",
                      proc.stderr)

    def test_invalid_statuses_warn_and_fall_back(self):
        proc, found = self.run_case("mapped-invalid-statuses")
        self.assertIn("key 'statuses' must map each type to a non-empty list of strings",
                      proc.stderr)
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'type'"), found)


class StatelessTypesTest(CaseRunnerTest):
    """Intent: types a vault declares stateless in stateless_types (concepts,
    MOCs, snapshots) need no status, while every other type still does, so a
    vault whose contract says those notes carry no estado gets no false
    missing-field errors.
    """

    CONCEPT = "02-Conocimiento/Interés compuesto.md"

    def test_a_stateless_type_needs_no_status_but_others_still_do(self):
        _, found = self.run_case("mapped-vault")
        self.assertNotIn(self.CONCEPT, {f[1] for f in found})
        self.assertIn(("missing-field", "01-Backlog/05 Sin Estado.md", None,
                       "missing frontmatter field 'estado'"), found)

    def test_without_stateless_types_the_concept_must_have_a_status(self):
        _, found = self.run_case("stateless-types-omitted")
        self.assertIn(("missing-field", self.CONCEPT, None,
                       "missing frontmatter field 'estado'"), found)

    def test_a_stateless_type_still_needs_its_date(self):
        _, found = self.run_case("stateless-type-missing-date")
        self.assertEqual(found, {
            ("missing-field", self.CONCEPT, None,
             "missing frontmatter field 'actualizado'")
        })

    def test_type_words_match_case_insensitively(self):
        _, found = self.run_case("stateless-types-case-insensitive")
        self.assertEqual(found, set())

    def test_invalid_stateless_types_warn_and_fall_back(self):
        proc, found = self.run_case("stateless-types-invalid")
        self.assertIn("key 'stateless_types' must be a non-empty list of strings",
                      proc.stderr)
        self.assertIn(("missing-field", "01-Backlog/01 En Curso.md", None,
                       "missing frontmatter field 'type'"), found)


class StandardKeysOnRootNotesTest(CaseRunnerTest):
    """Intent: hub-sync reads PROJECT.md under the standard type, status and
    updated keys when the mapping names no project_fields, so a mapped vault may
    keep those keys on its root NOW.md, PROJECT.md and README.md; every other
    note still needs the vault's own keys.
    """

    def test_root_notes_with_standard_keys_pass(self):
        _, found = self.run_case("root-notes-standard-keys")
        self.assertEqual(found, set())

    def test_a_root_note_may_mix_mapped_and_standard_keys(self):
        _, found = self.run_case("root-note-mixed-keys")
        self.assertEqual(found, set())

    def test_the_mapped_key_wins_over_the_standard_one(self):
        _, found = self.run_case("root-note-mapped-key-wins")
        self.assertEqual(found, {
            ("status-vocabulary", "PROJECT.md", 5,
             "estado 'pausado' is not allowed for type 'project'")
        })

    def test_values_under_standard_keys_are_still_checked(self):
        _, found = self.run_case("root-notes-standard-values-checked")
        self.assertEqual(found, {
            ("status-vocabulary", "NOW.md", 3,
             "status 'on hold' contains spaces; use one kebab-case token"),
            ("bad-date", "NOW.md", 4,
             "updated '18/12/2026' is not a valid YYYY-MM-DD date"),
            ("status-vocabulary", "PROJECT.md", 3,
             "status 'soon' is not allowed for type 'project'"),
        })

    def test_a_field_missing_under_both_names_is_reported_under_the_mapped_one(self):
        _, found = self.run_case("root-note-missing-field-mapped-name")
        self.assertEqual(found, {
            ("missing-field", "PROJECT.md", None,
             "missing frontmatter field 'estado'")
        })

    def test_other_notes_still_need_the_mapped_keys(self):
        _, found = self.run_case("non-root-notes-need-mapped-keys")
        for rel in ("01-Backlog/README.md", "01-Backlog/01 En Curso.md"):
            missing = {f[3] for f in found if f[1] == rel and f[0] == "missing-field"}
            self.assertEqual(missing, {"missing frontmatter field 'tipo'",
                                       "missing frontmatter field 'estado'",
                                       "missing frontmatter field 'actualizado'"})


# Runs the checker under an audit hook that records every path the process
# opens or lists, so a test can prove a folder was never touched.
AUDIT_RUNNER = """
import os, runpy, sys
seen = []
def hook(event, args):
    if event in ("open", "os.scandir", "os.listdir") and args and args[0] is not None:
        seen.append(os.fsdecode(args[0]) if not isinstance(args[0], int) else "")
sys.addaudithook(hook)
script, log = sys.argv[1], sys.argv[2]
sys.argv = [script] + sys.argv[3:]
try:
    runpy.run_path(script, run_name="__main__")
finally:
    with open(log, "w", encoding="utf-8") as fh:
        fh.write("\\n".join(seen))
"""


class GitignoredFoldersTest(CaseRunnerTest):
    """Intent: files and folders the vault's root .gitignore lists (a Datos/
    folder of bank exports) are never walked or read, so the checker neither
    opens them nor reports findings inside them.
    """

    def opened(self):
        vault, expected = load_case("gitignored-folders")
        for rel in ("privado/notas/Acta.md", "Datos/export/conversations.md",
                    "Archivo/Datos/Resumen.md", "01-Backlog/extracto.csv",
                    "01-Backlog/extracto.md"):
            self.assertTrue(os.path.isfile(os.path.join(vault, *rel.split("/"))),
                            f"missing fixture file {rel}")
        log = os.path.join(self.tmp, "opened.txt")
        runner = os.path.join(self.tmp, "runner.py")
        with open(runner, "w", encoding="utf-8") as fh:
            fh.write(AUDIT_RUNNER)
        report = os.path.join(self.tmp, "report.json")
        proc = subprocess.run([sys.executable, "-I", runner, SCRIPT, log, vault,
                               "--today", expected["as_of"], "--json", report],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with open(log, encoding="utf-8") as fh:
            paths = {os.path.relpath(p, vault).replace(os.sep, "/")
                     for p in fh.read().splitlines()
                     if p and os.path.isabs(p) and p.startswith(vault)}
        with open(report, encoding="utf-8") as fh:
            return paths, json.load(fh)

    def test_ignored_folders_and_files_are_never_opened_or_listed(self):
        paths, _ = self.opened()
        self.assertIn("01-Backlog/01 En Curso.md", paths)
        touched = sorted(p for p in paths if p.startswith(("privado", "Datos"))
                         or "extracto" in p)
        self.assertEqual(touched, [])

    def test_a_root_anchored_pattern_ignores_only_the_root_folder(self):
        paths, report = self.opened()
        self.assertIn("Archivo/Datos/Resumen.md", paths)
        found = {(f["check"], f["path"]) for f in report["findings"]}
        self.assertIn(("missing-field", "Archivo/Datos/Resumen.md"), found)

    def test_nothing_inside_ignored_paths_is_reported(self):
        _, found = self.run_case("gitignored-folders")
        self.assertEqual({f[1] for f in found}, {"Archivo/Datos/Resumen.md"})

    def test_without_the_gitignore_the_folders_are_audited(self):
        _, found = self.run_case("gitignored-folders-without-gitignore")
        reported = {f[1] for f in found}
        self.assertTrue({"privado/notas/Acta.md", "Datos/export/conversations.md",
                         "01-Backlog/extracto.md"} <= reported)

    def test_reversed_character_range_in_gitignore_does_not_stop_the_check(self):
        proc, found = self.run_case("gitignore-reversed-range")
        self.assertEqual(proc.stderr, "")
        self.assertEqual(found, {
            ("broken-link", "PROJECT.md", 11, "broken wikilink [[Missing]]"),
        })


class FrontmatterAliasesTest(CaseRunnerTest):
    """Intent: [[X]] resolves to a note whose frontmatter `aliases` lists X, as
    Obsidian does, so decision notes linked by a short alias such as [[D-03]]
    are not reported as broken links or orphans (OBA-45).
    """

    def test_flow_block_scalar_and_legacy_aliases_resolve_like_obsidian(self):
        _, found = self.run_case("frontmatter-aliases")
        broken = {f[3] for f in found if f[0] == "broken-link"}
        self.assertEqual(broken, {"broken wikilink [[D-99]]",
                                  "broken wikilink [[03-Decisions/D-01]]"})

    def test_a_note_linked_only_by_its_alias_is_not_an_orphan(self):
        _, found = self.run_case("frontmatter-aliases")
        self.assertEqual({f for f in found if f[0] == "orphan"}, set())

    def test_without_aliases_the_alias_links_are_broken(self):
        _, found = self.run_case("frontmatter-aliases-removed")
        broken = {f[3] for f in found if f[0] == "broken-link"}
        self.assertIn("broken wikilink [[D-01]]", broken)
        self.assertIn(("orphan", "03-Decisions/2026-01-01 First.md", None,
                       "no other note links here"), found)


class RootReadmeFrontmatterTest(CaseRunnerTest):
    """Intent: a root README.md is often a repository's GitHub page with no
    frontmatter, so the checker does not report missing type, status and updated
    on it, while still checking a root README.md that has frontmatter and any
    nested README.md (PR #29).
    """

    def test_root_readme_without_frontmatter_passes_in_standard_and_mapped_vaults(self):
        _, found_mapped = self.run_case("root-readme-plain-mapped")
        self.assertEqual(found_mapped, set())
        _, found_standard = self.run_case("root-readme-plain-standard")
        self.assertEqual(found_standard, set())

    def test_root_readme_without_frontmatter_still_checks_links_and_secrets(self):
        _, found = self.run_case("root-readme-plain-links-and-secrets")
        self.assertEqual({f[0] for f in found}, {"broken-link", "secret"})

    def test_root_readme_with_partial_frontmatter_reports_missing_fields(self):
        _, found_mapped = self.run_case("root-readme-partial-mapped")
        self.assertEqual(found_mapped, {
            ("missing-field", "README.md", None, "missing frontmatter field 'estado'"),
            ("missing-field", "README.md", None, "missing frontmatter field 'actualizado'"),
        })
        _, found_standard = self.run_case("root-readme-partial-standard")
        self.assertEqual(found_standard, {
            ("missing-field", "README.md", None, "missing frontmatter field 'status'"),
            ("missing-field", "README.md", None, "missing frontmatter field 'updated'"),
        })

    def test_root_readme_with_unrelated_or_bad_frontmatter_is_checked(self):
        _, found_unrelated = self.run_case("root-readme-unrelated-frontmatter")
        self.assertEqual({f[3] for f in found_unrelated if f[0] == "missing-field"}, {
            "missing frontmatter field 'tipo'",
            "missing frontmatter field 'estado'",
            "missing frontmatter field 'actualizado'",
        })
        _, found_bad = self.run_case("root-readme-bad-frontmatter")
        self.assertEqual(found_bad, {
            ("status-vocabulary", "README.md", 3,
             "status 'soon' is not allowed for type 'project'"),
            ("bad-date", "README.md", 4,
             "updated '18/12/2026' is not a valid YYYY-MM-DD date"),
        })

    def test_nested_readme_without_frontmatter_is_still_flagged(self):
        _, found = self.run_case("nested-readme-without-frontmatter")
        self.assertEqual({f[3] for f in found if f[0] == "missing-field"}, {
            "missing frontmatter field 'tipo'",
            "missing frontmatter field 'estado'",
            "missing frontmatter field 'actualizado'",
        })


if __name__ == "__main__":
    unittest.main()
