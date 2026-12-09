# pinback.config.json

All fields optional. Put the file in your project folder (shared with the team) or in `~/.pinback/config.json` (just you).

```json
{
  "watchedFiles": [
    { "key": "AbC123def456GhI789jkL0", "name": "Checkout redesign", "type": "design" },
    { "key": "ZyX987wvu654TsR321qpO0", "name": "Workshop board", "type": "board" }
  ],
  "me": "Ray",
  "teammates": ["Marco", "Giulia"],
  "clients": [
    { "name": "Anna Rossi", "company": "ACME", "language": "it" },
    { "name": "John Smith", "company": "Northwind", "language": "en" }
  ],
  "language": "en",
  "timezone": "Europe/Rome",
  "staleDays": 7,
  "deliver": "chat",
  "discloseAgent": false,
  "signature": "— via PinBack",
  "autoReact": false,
  "replyTone": "friendly-professional",
  "brief": { "days": "Mon-Fri", "time": "09:00", "timezone": "Europe/Rome", "deliver": "chat" }
}
```

| Field | Meaning |
|---|---|
| `watchedFiles` | Files used when no link is given. `type`: design, board (FigJam), slides, make. |
| `me` | Your Figma name as it appears on comments (for "needs you" and "waiting on whom"). |
| `teammates` | Internal people. |
| `clients` | People who get client-safe replies; `language` sets their reply language. |
| `language` | Language of briefs and reports. |
| `staleDays` | Threads with no reply for this many days count as stale. |
| `deliver` | `chat`, or `slack:#channel` / `email:you@…` if your agent has that tool connected. |
| `discloseAgent` | Add the signature to replies so people know an agent helped. |
| `autoReact` | Lets PinBack add 👀 to new threads without asking. Nothing else is automatic. |
| `brief` | Saved by `/pinback schedule`. |
