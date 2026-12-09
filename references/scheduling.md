# Scheduling the brief

Scheduled runs are read-only. The prompt:

```
Use the pinback skill. Run "brief" for the watched files in <config path> since the last brief. Deliver to <target>. Read only: do not post, reply, react or edit anything.
```

## Option 1 — Claude cloud scheduled task (computer can be off)
Needs a paid Claude plan with Claude Code on the web. Create it with `/schedule` in Claude Code, at claude.ai/code/routines, or from the Desktop app (Scheduled → New task → remote). Attach the Figma connector and, if the brief should go to Slack/email, that connector too. Put the skill in the repo the task uses (`.claude/skills/pinback/`) along with `pinback.config.json`.

## Option 2 — Claude Desktop scheduled task (computer must be on)
Desktop app → Code → Scheduled → New task → local. Pick days and time; paste the prompt. If the computer was asleep, the run happens later; the brief still covers "since the last brief".

## Option 3 — GitHub Actions (any agent, runs in the cloud)
Create `.github/workflows/pinback-brief.yml` in a private repo containing the skill and config. Add secrets `ANTHROPIC_API_KEY` and `FIGMA_TOKEN`. API usage is billed to that key (a brief is a small run).

```yaml
name: PinBack brief
on:
  schedule:
    - cron: "0 8 * * 1-5"   # 08:00 UTC = 09:00 Rome in winter; adjust for DST
  workflow_dispatch:
jobs:
  brief:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          prompt: >
            Use the pinback skill in .claude/skills/pinback. Run "brief" for the watched
            files in pinback.config.json since the last brief, using scripts/pinback.py list
            (no Figma MCP here). Read only. Write the brief to brief.md.
        env:
          FIGMA_TOKEN: ${{ secrets.FIGMA_TOKEN }}
```

Delivery from Actions: add a step that posts `brief.md` to Slack (incoming webhook) or opens a GitHub issue. Check the current `claude-code-action` inputs in its README before use; names may change.
