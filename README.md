# Agent Skill Publisher

This repository publishes the `agent-skill-publisher` skill for Codex and compatible agent skill directories.

Install or update it from GitHub:

```bash
curl -fsSL https://raw.githubusercontent.com/zzw4257/agent-skill-publisher/main/agent-skill-publisher/scripts/install_or_update_skill.py \
  -o /tmp/install_or_update_skill.py \
  && python3 /tmp/install_or_update_skill.py \
    --repo zzw4257/agent-skill-publisher \
    --path agent-skill-publisher \
    --target both
```

If the repo is private, make sure GitHub SSH auth works first:

```bash
ssh -T -o BatchMode=yes git@github.com
gh auth status
```

Plain Codex install-only path:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo zzw4257/agent-skill-publisher \
  --path agent-skill-publisher \
  --method git
```

The built-in installer is install-only and aborts when the destination already exists. Use this repo's `install_or_update_skill.py` when you want repeatable one-command updates for `~/.codex/skills`, `~/.agents/skills`, or both.
