# Optional pre-commit hook

For a vault that is a git repository, a pre-commit hook can block commits that introduce errors (broken links, bad frontmatter, literal secrets). Warnings never block. The hook is optional; the skill works without it.

## Install

1. Decide where the checker lives on your machine. The path is machine-specific, so keep it out of anything you publish.
2. In the vault, create `.git/hooks/pre-commit` with this content, replacing the path:

```sh
#!/bin/sh
# Refresh 99-Meta/Health.md and block the commit when the vault has health errors.
CHECKER="/path/to/obsidian-agents/skills/maintain-vault/scripts/vault_health.py"
VAULT="$(git rev-parse --show-toplevel)"
python3 "$CHECKER" "$VAULT" --note --strict >&2
```

3. Make it executable: `chmod +x .git/hooks/pre-commit`.

The checker rewrites `99-Meta/Health.md` (refusing to overwrite an existing file without the `<!-- generated-by: vault-health -->` marker) and exits 1 under `--strict` only when it finds errors, which makes git abort the commit. It prints the findings to the terminal. Skip it once with `git commit --no-verify`.

## Keep `Health.md` and `health.json` fresh

- If you track `99-Meta/Health.md` in git, stage it in the same hook (`git add 99-Meta/Health.md`) before checking the exit code, or add it to the vault's `.gitignore` if you keep it local.
- Add `--json` to the same command to also rewrite `99-Meta/health.json` on every commit (and either stage it with `git add 99-Meta/health.json` or list it in `.gitignore`).
