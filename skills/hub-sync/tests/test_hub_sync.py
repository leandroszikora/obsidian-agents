"""Tests for hub_sync.py against English-keyed and Spanish-keyed fixture vaults.

Intent: hub-sync must read a Hub registry note, open each registered vault
read-only, read PROJECT.md hub fields and optional 99-Meta/obsidian-agents.json,
count backlog items by mapped canonical status, read 99-Meta/health.json when
present, write one generated note per project carrying its generator marker,
and refuse to overwrite any existing note that lacks the marker (OBA-13 part 1).
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "hub_sync.py")
FIXTURE_EN = os.path.join(HERE, "fixture-vault-en")
FIXTURE_ES = os.path.join(HERE, "fixture-vault-es")
TODAY = "2026-12-20"


def run_sync(hub, *args):
    return subprocess.run(
        [sys.executable, "-I", SCRIPT, hub, "--today", TODAY, *args],
        capture_output=True,
        text=True,
    )


def snapshot_tree(root):
    snap = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for fname in sorted(filenames):
            full = os.path.join(dirpath, fname)
            rel = os.path.relpath(full, root)
            with open(full, "rb") as fh:
                snap[rel] = fh.read()
    return snap


class HubSyncTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.hub = os.path.join(self.tmp, "hub")
        self.vault_en = os.path.join(self.tmp, "vault-en")
        self.vault_es = os.path.join(self.tmp, "vault-es")
        shutil.copytree(FIXTURE_EN, self.vault_en)
        shutil.copytree(FIXTURE_ES, self.vault_es)
        os.makedirs(os.path.join(self.hub, "99-Meta"), exist_ok=True)
        os.makedirs(os.path.join(self.hub, "Projects"), exist_ok=True)
        self.write_registry(
            "| Project | Vault Path | Note |\n"
            "|---|---|---|\n"
            "| Alpha | `../vault-en` | Alpha App |\n"
            "| Beta | `../vault-es` | |\n"
            "| Manual Only | - | |\n"
        )

    def write_registry(self, table):
        path = os.path.join(self.hub, "99-Meta", "Vault Registry.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(
                "---\n"
                "type: reference\n"
                "status: active\n"
                "updated: 2026-12-20\n"
                "---\n\n"
                "# Vault Registry\n\n"
                + table
            )

    def read_project(self, filename):
        with open(os.path.join(self.hub, "Projects", filename), encoding="utf-8") as fh:
            return fh.read()

    def test_syncs_english_and_spanish_vaults_with_counts_and_health(self):
        before_en = snapshot_tree(self.vault_en)
        before_es = snapshot_tree(self.vault_es)

        proc = run_sync(self.hub, "--strict")
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("Hub sync complete: 2 synced, 0 warnings", proc.stdout)

        en_note = self.read_project("Alpha App.md")
        self.assertIn("<!-- generated-by: hub-sync -->", en_note)
        self.assertIn('name: "Alpha App"', en_note)
        self.assertIn("status: active", en_note)
        self.assertIn('phase: "Phase 2"', en_note)
        self.assertIn('next: "Ship hub-sync #1"', en_note)
        self.assertIn("updated: 2026-12-19", en_note)
        self.assertIn('repo: "example/alpha-app"', en_note)
        self.assertIn("open_items: 4", en_note)
        self.assertIn("idea: 1", en_note)
        self.assertIn("ready: 1", en_note)
        self.assertIn("in_progress: 1", en_note)
        self.assertIn("blocked: 1", en_note)
        self.assertIn("done: 1", en_note)
        self.assertIn("discarded: 1", en_note)
        self.assertIn("health_status: warnings", en_note)
        self.assertIn("health_errors: 0", en_note)
        self.assertIn("health_warnings: 2", en_note)
        self.assertIn("health_notes: 9", en_note)
        self.assertIn("health_as_of: 2026-12-19", en_note)

        es_note = self.read_project("Proyecto Beta.md")
        self.assertIn("<!-- generated-by: hub-sync -->", es_note)
        self.assertIn('name: "Proyecto Beta"', es_note)
        self.assertIn("status: active", es_note)
        self.assertIn('phase: "Fase 1"', es_note)
        self.assertIn('next: "Revisar tablero"', es_note)
        self.assertIn("updated: 2026-12-18", es_note)
        self.assertIn('repo: "example/proyecto-beta"', es_note)
        self.assertIn("open_items: 5", es_note)
        self.assertIn("idea: 1", es_note)
        self.assertIn("ready: 1", es_note)
        self.assertIn("in_progress: 2", es_note)
        self.assertIn("blocked: 1", es_note)
        self.assertIn("done: 1", es_note)
        self.assertIn("discarded: 1", es_note)
        self.assertIn("health_status: unknown", es_note)
        self.assertNotIn("health_errors:", es_note)

        # Project vaults must never be modified by hub-sync.
        self.assertEqual(snapshot_tree(self.vault_en), before_en)
        self.assertEqual(snapshot_tree(self.vault_es), before_es)

    def test_rerun_overwrites_generated_notes_and_leaves_manual_notes_alone(self):
        manual_path = os.path.join(self.hub, "Projects", "Manual Only.md")
        manual_body = "---\ntype: project\nstatus: active\nsource: manual\n---\n\n# Manual Only\n"
        with open(manual_path, "w", encoding="utf-8") as fh:
            fh.write(manual_body)

        first = run_sync(self.hub, "--strict")
        self.assertEqual(first.returncode, 0, msg=first.stderr)
        second = run_sync(self.hub, "--strict")
        self.assertEqual(second.returncode, 0, msg=second.stderr)

        with open(manual_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), manual_body)

    def test_refuses_to_overwrite_existing_note_without_generator_marker(self):
        target = os.path.join(self.hub, "Projects", "Alpha App.md")
        handwritten = "---\ntype: project\nstatus: active\n---\n\n# Hand-written note\n"
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(handwritten)

        proc = run_sync(self.hub)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("refusing to overwrite", proc.stderr)
        with open(target, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), handwritten)

    def test_unmapped_status_and_missing_vault_trigger_strict_exit_1(self):
        bad_item = os.path.join(self.vault_es, "01-Backlog", "08 Rara.md")
        with open(bad_item, "w", encoding="utf-8") as fh:
            fh.write("---\ntipo: tarea\nestado: en-pausa\n---\n\n# Rara\n")
        self.write_registry(
            "| Project | Vault Path |\n"
            "|---|---|\n"
            "| Beta | `../vault-es` |\n"
            "| Ghost | `../does-not-exist` |\n"
        )

        non_strict = run_sync(self.hub)
        self.assertEqual(non_strict.returncode, 0)
        self.assertIn("unmapped status 'en-pausa'", non_strict.stderr)
        self.assertIn("vault directory not found", non_strict.stderr)
        es_note = self.read_project("Proyecto Beta.md")
        self.assertIn("unmapped_items: 1", es_note)

        strict = run_sync(self.hub, "--strict")
        self.assertEqual(strict.returncode, 1)

    def test_missing_registry_exits_2(self):
        os.remove(os.path.join(self.hub, "99-Meta", "Vault Registry.md"))
        proc = run_sync(self.hub)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("registry note not found", proc.stderr)


if __name__ == "__main__":
    unittest.main()
