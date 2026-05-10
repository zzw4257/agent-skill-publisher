# Publishing Reference

## Repository Layout

Prefer one skill folder per repo when the repo's only purpose is publishing a skill:

```text
repo/
├── README.md
└── skill-name/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── scripts/
    └── references/
```

For a multi-skill repo, keep paths stable:

```text
repo/
└── skills/
    ├── skill-a/
    └── skill-b/
```

Install commands must name the exact skill path, not just the repository.

## Preflight

Run these before publishing:

```bash
ssh -T -o BatchMode=yes -o StrictHostKeyChecking=accept-new git@github.com
gh auth status
git ls-remote git@github.com:OWNER/REPO.git HEAD
```

Interpretation:

- `successfully authenticated, but GitHub does not provide shell access` means SSH auth works.
- `Git operations protocol: ssh` in `gh auth status` means `gh` is aligned with SSH git operations.
- `Repository not found` from `git ls-remote` usually means the repo has not been created or the account lacks access.

## Create And Push

```bash
git init
git add README.md skill-name
git commit -m "Publish skill for GitHub installation"
gh repo create OWNER/REPO --private --source . --remote origin
git remote set-url origin git@github.com:OWNER/REPO.git
git push -u origin main
```

Use `--public` instead of `--private` when the skill should be broadly installable without authentication.

## One-command Install Or Update

For this repo's helper:

```bash
python3 scripts/install_or_update_skill.py --repo OWNER/REPO --path skill-name --target codex
python3 scripts/install_or_update_skill.py --repo OWNER/REPO --path skill-name --target agents
python3 scripts/install_or_update_skill.py --repo OWNER/REPO --path skill-name --target both
```

For a user who does not have the repo cloned:

```bash
curl -fsSL https://raw.githubusercontent.com/OWNER/REPO/main/skill-name/scripts/install_or_update_skill.py \
  -o /tmp/install_or_update_skill.py \
  && python3 /tmp/install_or_update_skill.py --repo OWNER/REPO --path skill-name --target both
```

For public Codex install-only behavior:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo OWNER/REPO \
  --path skill-name \
  --method git
```

The built-in installer aborts if the destination already exists. Use `install_or_update_skill.py` when the requirement is idempotent update.

## Target Directories

Default roots:

- Codex skills: `${CODEX_HOME:-$HOME/.codex}/skills`
- Agent skills: `${AGENTS_HOME:-$HOME/.agents}/skills`

Use `--dest /absolute/path/to/skills-root` for any other agent runtime.

## Update Semantics

The updater clones the requested repo/ref into a temporary directory, sparse-checks out the requested path, validates `SKILL.md`, copies into a temporary sibling directory under the destination root, backs up any existing install, then renames the new copy into place.

This intentionally avoids partial updates when a network or copy step fails.

## Troubleshooting

- If SSH works but `gh repo create` fails, inspect `gh auth status` and token scopes.
- If `git clone` over SSH fails on a restrictive network, retry after confirming DNS and TCP reachability to `github.com:22`.
- If public users cannot install, either make the repo public or give them GitHub credentials with repo access.
- If the skill does not trigger after installation, restart Codex or the relevant agent runtime so it reloads the skill index.
