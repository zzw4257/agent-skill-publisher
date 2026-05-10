---
name: agent-skill-publisher
description: Publish Codex or agent skills from GitHub and produce one-command install/update flows. Use when Codex needs to package a skill repository, verify GitHub SSH or gh authentication, create or update a GitHub repo, generate install commands for ~/.codex/skills or ~/.agents/skills, or help others update agent skills from a repo path such as github.com/owner/repo/tree/main/skill-name.
---

# Agent Skill Publisher

Use this skill to turn a local skill folder into a GitHub-published skill that other agents can install or update with one command.

## Workflow

1. Inspect the local skill folder.
   - Require `SKILL.md` with `name` and `description`.
   - Prefer `agents/openai.yaml` when the skill is meant to show clean UI metadata.
   - Keep extra human docs outside the skill folder unless they are agent-useful references.

2. Check network and authentication before publishing.
   - Prefer SSH for git operations: `ssh -T -o BatchMode=yes git@github.com`.
   - Check `gh auth status` when repo creation, visibility changes, or release work is needed.
   - If SSH or GitHub API checks fail, diagnose before editing publish commands.

3. Validate the skill.
   - Run the system validator when available:
     `python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py <skill-dir>`
   - Confirm bundled scripts execute enough to prove their core path.

4. Publish to GitHub.
   - Use an SSH remote: `git@github.com:<owner>/<repo>.git`.
   - If the repo does not exist and `gh` is authenticated, create it with `gh repo create`.
   - Commit with a message that records the publishing intent and verification.

5. Give users one-command install/update commands.
   - Prefer this skill's helper script for idempotent updates:
     `python3 scripts/install_or_update_skill.py --repo owner/repo --path skill-name --target both`
   - For plain Codex install-only flows, the built-in installer can also install from GitHub:
     `python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py --repo owner/repo --path skill-name --method git`

## Helper Script

Use `scripts/install_or_update_skill.py` when the user wants a reusable installer/updater for multiple agent skill directories.

Common examples:

```bash
python3 agent-skill-publisher/scripts/install_or_update_skill.py \
  --repo zzw4257/agent-skill-publisher \
  --path agent-skill-publisher \
  --target both
```

```bash
python3 agent-skill-publisher/scripts/install_or_update_skill.py \
  --url git@github.com:zzw4257/agent-skill-publisher.git \
  --path agent-skill-publisher \
  --target codex \
  --ref main
```

The script installs or replaces the target skill atomically, keeps a timestamped backup of a previous install, validates that the source has `SKILL.md`, and supports `codex`, `agents`, `both`, or explicit `--dest` roots.

## Reference

Read `references/publishing.md` when you need exact publishing commands, repository layout guidance, or troubleshooting for SSH, `gh`, or GitHub path installs.
