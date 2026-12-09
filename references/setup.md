# PinBack setup

## 1. Install the skill
- **Claude Code:** copy the `pinback` folder to `~/.claude/skills/pinback/` (all projects) or `<project>/.claude/skills/pinback/`.
- **Claude app (paid plans):** upload `pinback.zip` in the Skills section of Settings (the menu name can differ between app versions).
- **Codex / Cursor:** copy the folder into the agent's skills folder, or reference `SKILL.md` from the project's agent instructions.

## 2. Connect Figma's official MCP server (for reading and design edits)
Follow Figma's guide for your agent (Claude, Codex, Cursor). Check: ask the agent "who am I in Figma?" — it should answer with your Figma name.

## 3. Create a Figma token (only for replies, reactions, re-pinning)
1. Figma → Settings → Security → **Personal access tokens** → Generate new token.
2. Scopes: `file_comments:read`, `file_comments:write`, `current_user:read`. Expiry: your choice (90 days is sensible).
3. Store it as an environment variable, never in a file you share:
   - macOS/Linux: add `export FIGMA_TOKEN="figd_…"` to `~/.zshrc` or `~/.bashrc`, then open a new terminal.
   - Windows (PowerShell): `setx FIGMA_TOKEN "figd_…"`, then open a new terminal.
   - Cloud scheduled tasks: add `FIGMA_TOKEN` as a secret/environment variable in the task settings.
Replies are posted as the token's owner.

## 4. Optional config
Create `pinback.config.json` in your project (or `~/.pinback/config.json`). See `config-template.md`.

## 5. Run the doctor
Ask: "/pinback doctor". Fixes for common ❌:

| ❌ | Fix |
|---|---|
| Figma MCP missing | Connect Figma's MCP server in your agent, restart the agent. |
| `FIGMA_TOKEN not set` | Step 3; open a new terminal/session afterwards. |
| 403 on a file | The token's account can't open that file, or the token lacks `file_comments:*` scopes. |
| 404 on a file | Wrong file key (copy it from the URL after `/design/`), or no access. |
| 429 | Figma rate limit. Wait a minute. |
| Python not found | Install Python 3.9+ (`python3 --version`). |
