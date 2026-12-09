# PinBack

**Figma comments → agent work.** A free skill for Claude (and other agents that read SKILL.md) that reads your Figma comments, briefs you, sorts them into a to-do list, helps fix the design, and replies in the thread — with your approval at every write.

Built on Figma's official MCP server (reading, screenshots, design edits) plus a tiny standard-library Python helper for what the MCP can't do yet (replies, reactions, re-pinning).

## What it does (v1.0)
- **Brief** — new, needs-you, stale, resolved, and *waiting on whom*, across your watched files. On demand or **scheduled at the time you choose**.
- **Triage** — bug / change / question / decision, priority, duplicates, conflicts, and an **unclear-comment detector** that drafts clarifying questions instead of guessing.
- **Fix** — design changes on a duplicated page, before/after screenshots, you approve.
- **Reply** — posts in the thread from your account; **client-safe tone** and the client's language.
- **Annotate** — settled decisions become **Dev Mode annotations** on the frame.
- **Orphans** — finds comments whose layer was deleted or moved, and re-pins them.
- **Doctor** — checks the Figma connector, token and file access, and tells you the fix.

## Quick start
1. Copy `pinback/` into `~/.claude/skills/` (Claude Code) or upload `pinback.zip` in the Claude app.
2. Connect Figma's MCP server in your agent.
3. (For replies) set `FIGMA_TOKEN` — see `references/setup.md`.
4. Say: **"/pinback doctor"**, then **"brief me on <Figma link>"**.

## Commands
`brief` · `triage` · `fix` · `reply` · `annotate` · `orphans` · `report` · `schedule` · `doctor` — or just ask in plain words.

## Current Figma limits (and how PinBack handles them)
- Figma's official MCP can read comments but not write them, so replies use a personal access token (set once). Replies post as the token's owner.
- Figma's API can't resolve comments, so PinBack replies "✅ Done" and tracks closed threads.
- When Figma adds write access to its MCP, PinBack will switch to it — no token needed.

## Other limits
- Scheduled briefs need a scheduling-capable agent plan (or GitHub Actions).
- Reads only the files you give it or list in `pinback.config.json`.

## Privacy
No PinBack server. Comments go from Figma to your agent and nowhere else. The token stays in your environment. Local state lives in `~/.pinback/`.

## License
MIT. Made by Raymond Joshua · https://github.com/raymondjoshua/pinback
