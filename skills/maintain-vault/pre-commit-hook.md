# Optional pre-commit hook

For a vault that is a git repository, a pre-commit hook can block commits that introduce errors (broken links, bad frontmatter, literal secrets). Warnings never block. The hook is optional; the skill works without it.

## Install

1. Decide where the checker lives on your machine. The path is machine-specific, so keep it out of anything you publish.
2. In the vault, create `.git/hooks/pre-commit` with this content, replacing the path:

```sh
#!/bin/sh
# Block the commit when the vault has health errors.
CHECKER="/path/to/obsidian-agents/skills/maintain-vault/scripts/vault_health.py"
python3 "$CHECKER" "$(git rev-parse --show-toplevel)" --strict >&2
```

3. Make it executable: `chmod +x .git/hooks/pre-commit`.

The checker exits 1 under `--strict` only when it finds errors, which makes git abort the commit. It prints the findings to the terminal. Skip it once with `git commit --no-verify`.

## Keep `health.json` fresh

Add `--json` to the command to rewrite `99-Meta/health.json` on every commit. Stage it in the same hook with `git add 99-Meta/health.json` if you track it, or list it in the vault's `.gitignore` if you do not.
