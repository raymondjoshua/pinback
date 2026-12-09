#!/usr/bin/env python3
"""PinBack helper: Figma comment writes, reads (fallback) and local state.

Standard library only. Prints JSON to stdout. Exit code 0 = ok, 1 = error.

Token: set FIGMA_TOKEN (personal access token, scopes file_comments:read,
file_comments:write, current_user:read). FIGMA_OAUTH_TOKEN is used instead
when set (sent as a Bearer token).

Examples
  pinback.py doctor
  pinback.py list AbC123 --unresolved
  pinback.py reply AbC123 1234567 "Done: spacing set to 24 px."
  pinback.py post AbC123 "Moved from an older thread" --node 12:34
  pinback.py react AbC123 1234567 :eyes:
  pinback.py state get lastBriefAt
  pinback.py state set lastBriefAt 2026-12-09T09:00:00+01:00
  pinback.py state close AbC123 1234567
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://api.figma.com"
HOME = Path(os.environ.get("PINBACK_HOME", Path.home() / ".pinback"))
STATE_FILE = HOME / "state.json"
CONFIG_NAMES = ["pinback.config.json"]


# ---------- output ----------

def out(data, code=0):
    print(json.dumps(data, ensure_ascii=False, indent=2))
    sys.exit(code)


def fail(message, **extra):
    out({"ok": False, "error": message, **extra}, 1)


# ---------- config ----------

def find_config():
    """Project config first, then the user-level one."""
    for name in CONFIG_NAMES:
        p = Path.cwd() / name
        if p.exists():
            return p
    p = HOME / "config.json"
    return p if p.exists() else None


def load_config():
    p = find_config()
    if not p:
        return None, {}
    try:
        return p, json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        fail(f"Config file is not valid JSON: {p} ({e})")


# ---------- HTTP ----------

def auth_headers():
    oauth = os.environ.get("FIGMA_OAUTH_TOKEN")
    if oauth:
        return {"Authorization": f"Bearer {oauth}"}
    pat = os.environ.get("FIGMA_TOKEN") or os.environ.get("PINBACK_FIGMA_TOKEN")
    if pat:
        return {"X-Figma-Token": pat}
    return None


def request(method, path, body=None, query=None, retries=3):
    headers = auth_headers()
    if headers is None:
        fail("No Figma token. Set FIGMA_TOKEN (see references/setup.md). "
             "Reading through the Figma MCP works without it; writing needs it.")
    url = API + path
    if query:
        url += "?" + urllib.parse.urlencode(query)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers = {**headers, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries:
                wait = int(e.headers.get("Retry-After", "5"))
                time.sleep(min(max(wait, 1), 60))
                continue
            detail = e.read().decode("utf-8", "replace")[:500]
            hint = {
                401: "Token rejected by Figma (wrong, revoked or expired). Create a new one.",
                400: "Bad request (check the comment id is a root comment, or the emoji shortcode).",
                403: "Token invalid, expired, or missing a scope (file_comments:read / file_comments:write).",
                404: "File or comment not found, or this account cannot open the file.",
                429: "Rate limited by Figma. Wait a minute and retry.",
            }.get(e.code, "Figma API error.")
            fail(hint, status=e.code, detail=detail)
        except urllib.error.URLError as e:
            fail(f"Network error reaching Figma: {e.reason}")
    fail("Gave up after retries.")


# ---------- state ----------

def read_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            fail(f"State file is corrupted: {STATE_FILE}. Rename it to start fresh.")
    return {}


def write_state(state):
    HOME.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STATE_FILE)


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------- commands ----------

def cmd_doctor(args):
    checks = []
    cfg_path, cfg = load_config()
    checks.append({"check": "config", "ok": True, "found": bool(cfg_path),
                   "detail": str(cfg_path) if cfg_path else
                   "No pinback.config.json (optional; needed for watched files, clients and schedules)."})
    headers = auth_headers()
    if not headers:
        checks.append({"check": "token", "ok": False,
                       "detail": "FIGMA_TOKEN not set. Reading via the Figma MCP still works; replies need a token."})
        out({"ok": False, "checks": checks}, 1)
    me = request("GET", "/v1/me")
    checks.append({"check": "token", "ok": True,
                   "detail": f"Signed in as {me.get('handle')} ({me.get('email', 'email hidden')})"})
    files = args.files.split(",") if args.files else [f.get("key") for f in cfg.get("watchedFiles", []) if f.get("key")]
    for key in files:
        key = key.strip()
        if not key:
            continue
        try:
            res = request_quiet("GET", f"/v1/files/{key}/comments")
            n = len(res.get("comments", []))
            checks.append({"check": f"file {key}", "ok": True, "detail": f"{n} comments readable"})
        except RuntimeError as e:
            checks.append({"check": f"file {key}", "ok": False, "detail": str(e)})
    ok = all(c["ok"] for c in checks)
    out({"ok": ok, "checks": checks}, 0 if ok else 1)


def request_quiet(method, path, **kw):
    """Like request() but raises instead of exiting, for per-file checks."""
    headers = auth_headers()
    url = API + path
    req = urllib.request.Request(url, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError({403: "No access or missing scope", 404: "Not found / no access"}.get(e.code, f"HTTP {e.code}"))
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error: {e.reason}")


def cmd_list(args):
    q = {"as_md": "true"} if args.md else None
    res = request("GET", f"/v1/files/{args.file}/comments", query=q)
    comments = res.get("comments", [])
    if args.unresolved:
        open_roots = {c["id"] for c in comments if not c.get("parent_id") and not c.get("resolved_at")}
        comments = [c for c in comments if c["id"] in open_roots or c.get("parent_id") in open_roots]
    slim = [{
        "id": c.get("id"),
        "parent_id": c.get("parent_id") or None,
        "author": (c.get("user") or {}).get("handle"),
        "created_at": c.get("created_at"),
        "resolved_at": c.get("resolved_at"),
        "message": c.get("message"),
        "node_id": (c.get("client_meta") or {}).get("node_id"),
        "page_id": c.get("page_id") or (c.get("client_meta") or {}).get("page_id"),
    } for c in comments]
    out({"ok": True, "file": args.file, "count": len(slim), "comments": slim})


def cmd_reply(args):
    res = request("POST", f"/v1/files/{args.file}/comments",
                  body={"message": args.text, "comment_id": args.comment})
    out({"ok": True, "posted": res.get("id"), "reply_to": args.comment})


def cmd_post(args):
    body = {"message": args.text}
    if args.node:
        body["client_meta"] = {"node_id": args.node.replace("-", ":"),
                               "node_offset": {"x": args.x, "y": args.y}}
    res = request("POST", f"/v1/files/{args.file}/comments", body=body)
    out({"ok": True, "posted": res.get("id"), "node": args.node})


def norm_emoji(e):
    e = e.strip()
    return e if e.startswith(":") and e.endswith(":") else f":{e.strip(':')}:"


def cmd_react(args):
    request("POST", f"/v1/files/{args.file}/comments/{args.comment}/reactions",
            body={"emoji": norm_emoji(args.emoji)})
    out({"ok": True, "reacted": norm_emoji(args.emoji), "comment": args.comment})


def cmd_unreact(args):
    request("DELETE", f"/v1/files/{args.file}/comments/{args.comment}/reactions",
            query={"emoji": norm_emoji(args.emoji)})
    out({"ok": True, "removed": norm_emoji(args.emoji), "comment": args.comment})


def cmd_delete(args):
    request("DELETE", f"/v1/files/{args.file}/comments/{args.comment}")
    out({"ok": True, "deleted": args.comment, "note": "Only your own comments can be deleted."})


def cmd_state(args):
    state = read_state()
    if args.action == "get":
        out({"ok": True, "key": args.key, "value": state.get(args.key)})
    if args.action == "set":
        try:
            value = json.loads(args.value)
        except (json.JSONDecodeError, TypeError):
            value = args.value
        state[args.key] = value
        write_state(state)
        out({"ok": True, "key": args.key, "saved": True})
    if args.action in ("close", "reopen"):
        closed = state.setdefault("closed", {}).setdefault(args.key, {})
        if args.action == "close":
            closed[args.value] = now_iso()
        else:
            closed.pop(args.value, None)
        write_state(state)
        out({"ok": True, "file": args.key, "comment": args.value, "closed": args.action == "close"})
    if args.action == "closed":
        out({"ok": True, "file": args.key, "closed": state.get("closed", {}).get(args.key, {})})
    if args.action == "path":
        out({"ok": True, "state": str(STATE_FILE), "config": str(find_config() or "")})


def main():
    p = argparse.ArgumentParser(prog="pinback.py", description="PinBack helper for Figma comments.",
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("doctor", help="Check token, config and file access")
    d.add_argument("--files", help="Comma-separated file keys (default: watched files in config)")
    d.set_defaults(func=cmd_doctor)

    l = sub.add_parser("list", help="List comments via REST (fallback when the Figma MCP is unavailable)")
    l.add_argument("file")
    l.add_argument("--unresolved", action="store_true")
    l.add_argument("--md", action="store_true", help="Return messages as markdown")
    l.set_defaults(func=cmd_list)

    r = sub.add_parser("reply", help="Reply in a thread (use the ROOT comment id)")
    r.add_argument("file"); r.add_argument("comment"); r.add_argument("text")
    r.set_defaults(func=cmd_reply)

    po = sub.add_parser("post", help="Post a new comment, optionally pinned to a node")
    po.add_argument("file"); po.add_argument("text")
    po.add_argument("--node", help="Node id, e.g. 12:34")
    po.add_argument("--x", type=float, default=0.0, help="Offset inside the node (px)")
    po.add_argument("--y", type=float, default=0.0)
    po.set_defaults(func=cmd_post)

    re_ = sub.add_parser("react", help="Add an emoji reaction, e.g. :eyes: or :white_check_mark:")
    re_.add_argument("file"); re_.add_argument("comment"); re_.add_argument("emoji")
    re_.set_defaults(func=cmd_react)

    ur = sub.add_parser("unreact", help="Remove your reaction")
    ur.add_argument("file"); ur.add_argument("comment"); ur.add_argument("emoji")
    ur.set_defaults(func=cmd_unreact)

    de = sub.add_parser("delete", help="Delete one of YOUR comments")
    de.add_argument("file"); de.add_argument("comment")
    de.set_defaults(func=cmd_delete)

    s = sub.add_parser("state", help="Local state: get/set <key> [value], close/reopen <file> <comment>, closed <file>, path")
    s.add_argument("action", choices=["get", "set", "close", "reopen", "closed", "path"])
    s.add_argument("key", nargs="?")
    s.add_argument("value", nargs="?")
    s.set_defaults(func=cmd_state)

    args = p.parse_args()
    if args.cmd == "state":
        needs = {"get": 1, "set": 2, "close": 2, "reopen": 2, "closed": 1, "path": 0}[args.action]
        have = sum(x is not None for x in (args.key, args.value))
        if have < needs:
            fail(f"'state {args.action}' needs {needs} argument(s).")
    args.func(args)


if __name__ == "__main__":
    main()
