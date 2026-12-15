#!/usr/bin/env python3
"""Castle Dispatch Phase 2: locally approved, fixed-operation execution and GitHub reporting.
This NEVER executes issue body text, shell commands or Codex CLI.
Python stdlib only. Read config from an owner-controlled local file outside Git.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import platform
import sqlite3
import stat
import sys
import urllib.request
import urllib.error

API = "https://api.github.com"
REPO = "jetbomb2012/command"

def request(method, path, token, payload=None):
    headers = {"Accept": "application/vnd.github+json",
               "User-Agent": "castle-dispatch-approved-actions/1",
               "Authorization": "Bearer " + token}
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(API + path, method=method,
                          headers=headers, data=data), timeout=20) as resp:
        return json.load(resp)

def pages(path, token):
    i = 1
    while True:
        sep = "&" if "?" in path else "?"
        items = request("GET", path + sep + "per_page=100&page=" + str(i), token)
        if not isinstance(items, list):
            raise RuntimeError("expected GitHub array")
        for obj in items:
            yield obj
        if len(items) < 100:
            return
        i += 1

def fixed_action(action):
    if action == "host_identity_readonly":
        return {"hostname": "REDACTED", "platform": platform.system(),
                "python": platform.python_version(),
                "observed_utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    raise RuntimeError("operation not allowlisted")

def load_token():
    token = os.environ.get("CASTLE_GITHUB_WRITE_TOKEN", "").strip()
    if token:
        return token
    token_path = pathlib.Path.home() / ".config/castle-dispatch/github-write-token"
    try:
        info = token_path.lstat()
    except FileNotFoundError as exc:
        raise RuntimeError("missing token file; token value never logged") from exc
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
        raise RuntimeError("token file must be a regular file owned by this user")
    if stat.S_IMODE(info.st_mode) & 0o077:
        raise RuntimeError("token file permissions must exclude group/other")
    token = token_path.read_text(encoding="utf-8").strip()
    if not token:
        raise RuntimeError("token file is empty; token value never logged")
    return token

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--role", choices=["68", "175"], required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--state-dir", required=True)
    p.add_argument("--apply", action="store_true", help="Execute fixed operation and post comment")
    args = p.parse_args()
    root = pathlib.Path(args.state_dir).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    os.chmod(root, 0o700)
    cfgpath = pathlib.Path(args.config).expanduser()
    if os.name == "posix" and cfgpath.stat().st_mode & 0o077:
        raise RuntimeError("config must not be readable by group/other")
    cfg = json.loads(cfgpath.read_text(encoding="utf-8"))
    if cfg.get("role") != args.role or cfg.get("repository") != REPO:
        raise RuntimeError("role/repository mismatch")
    entries = cfg.get("approved_actions")
    if not isinstance(entries, list):
        raise RuntimeError("approved_actions must be list")
    token = load_token()
    conn = sqlite3.connect(str(root / "actions.sqlite3"))
    conn.execute("""CREATE TABLE IF NOT EXISTS outcomes (
        work_key TEXT PRIMARY KEY, issue INTEGER NOT NULL, state TEXT NOT NULL,
        result_json TEXT, comment_url TEXT, updated_utc TEXT NOT NULL)""")
    conn.commit()
    results = []
    for item in entries:
        number = item["issue"]
        action = item["operation"]
        approved_revision = item["issue_updated_at"]
        if not isinstance(number, int) or number < 1 or action != "host_identity_readonly":
            raise RuntimeError("invalid approved item")
        # Config is operator-controlled; GitHub content can never choose the action.
        work_key = args.role + ":" + str(number) + ":" + approved_revision + ":" + action
        issue = request("GET", "/repos/" + REPO + "/issues/" + str(number), token)
        if "pull_request" in issue or issue.get("state") != "open":
            results.append({"issue": number, "status": "BLOCKED_NOT_OPEN_ISSUE"})
            continue
        if not args.apply:
            if issue.get("updated_at") != approved_revision:
                results.append({"issue": number, "status": "BLOCKED_REVISION_CHANGED"})
            else:
                results.append({"issue": number, "status": "DRY_RUN_APPROVED_CONFIG"})
            continue
        row = conn.execute("SELECT state,comment_url FROM outcomes WHERE work_key=?", (work_key,)).fetchone()
        if row and row[0] == "POSTED":
            results.append({"issue": number, "status": "ALREADY_POSTED", "url": row[1]})
            continue
        marker = "<!-- castle-dispatch-key: " + work_key + " -->"
        comment_path = "/repos/" + REPO + "/issues/" + str(number) + "/comments"
        existing = next((c for c in pages(comment_path, token)
                         if marker in (c.get("body") or "")), None)
        if existing:
            conn.execute("INSERT OR REPLACE INTO outcomes VALUES(?,?,?,?,?,?)",
                         (work_key,number,"POSTED",None,existing.get("html_url"),
                          dt.datetime.now(dt.timezone.utc).isoformat()))
            conn.commit()
            results.append({"issue": number, "status": "ALREADY_POSTED", "url": existing.get("html_url")})
            continue
        # GitHub may advance issue.updated_at when this program posts its comment.
        # Reconcile both local state and the unique marker before applying the revision guard.
        if issue.get("updated_at") != approved_revision:
            results.append({"issue": number, "status": "BLOCKED_REVISION_CHANGED"})
            continue
        # Keep durable state before action/report; do not silently retry ambiguous failures.
        if row and row[0] in ("EXECUTING", "POST_PENDING", "POST_UNCERTAIN"):
            results.append({"issue": number, "status": "BLOCKED_RECONCILE_LOCAL_STATE"})
            continue
        conn.execute("INSERT OR REPLACE INTO outcomes VALUES(?,?,?,?,?,?)",
                     (work_key,number,"EXECUTING",None,None,dt.datetime.now(dt.timezone.utc).isoformat()))
        conn.commit()
        outcome = fixed_action(action)
        conn.execute("UPDATE outcomes SET state='POST_PENDING',result_json=?,updated_utc=? WHERE work_key=?",
                     (json.dumps(outcome,ensure_ascii=False),dt.datetime.now(dt.timezone.utc).isoformat(),work_key))
        conn.commit()
        body = (marker + "\n[Codex-" + args.role + " 自動執行與復命]\n"
                + "接令來源：GitHub API；授權來源：主機本地固定清單（非工單正文）\n"
                + "操作：" + action + "\n結果：COMPLETED（唯讀主機身分檢查）\n"
                + "佐證：\u0060" + json.dumps(outcome,ensure_ascii=False) + "\u0060\n"
                + "限制：本執行器不執行任意指令、不呼叫 Codex CLI。")
        try:
            posted = request("POST", comment_path, token, {"body": body})
        except Exception:
            conn.execute("UPDATE outcomes SET state='POST_UNCERTAIN',updated_utc=? WHERE work_key=?",
                         (dt.datetime.now(dt.timezone.utc).isoformat(),work_key))
            conn.commit()
            raise RuntimeError("GitHub post uncertain; inspect comments before retry")
        url = posted.get("html_url", "")
        conn.execute("UPDATE outcomes SET state='POSTED',comment_url=?,updated_utc=? WHERE work_key=?",
                     (url,dt.datetime.now(dt.timezone.utc).isoformat(),work_key))
        conn.commit()
        results.append({"issue": number, "status": "POSTED", "url": url})
    blocked = any(str(result.get("status", "")).startswith("BLOCKED_") for result in results)
    print(json.dumps({"role":args.role,"mode":"APPLY" if args.apply else "DRY_RUN",
                      "results":results},ensure_ascii=False))
    return 2 if blocked else 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(json.dumps({"status":"FAILED","error_type":type(e).__name__,
                          "message":str(e) if not isinstance(e, urllib.error.HTTPError) else "GitHub HTTP error"}))
        sys.exit(1)
