#!/usr/bin/env python3
"""Castle dispatch: read-only GitHub polling, durable detection and ACK drafts.
No command execution and no GitHub mutations. Python 3.9+, standard library only.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import sqlite3
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

REPO = "jetbomb2012/command"
API = "https://api.github.com"
ROLE_NAMES = {"68": ("Codex-68", "國安大將軍"), "175": ("Codex-175",)}
def utcnow():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def api_list(path, token):
    page = 1
    while True:
        url = API + path + ("&" if "?" in path else "?") + "per_page=100&page=" + str(page)
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "castle-dispatch-readonly/1"}
        if token:
            headers["Authorization"] = "Bearer " + token
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as response:
            data = json.load(response)
        if not isinstance(data, list):
            raise RuntimeError("GitHub API returned non-list")
        yield from data
        if len(data) < 100:
            break
        page += 1

def init_db(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS observations (
        role TEXT NOT NULL, issue INTEGER NOT NULL, revision TEXT NOT NULL,
        first_seen TEXT NOT NULL, last_seen TEXT NOT NULL,
        status TEXT NOT NULL, PRIMARY KEY(role,issue,revision))""")
    conn.execute("""CREATE TABLE IF NOT EXISTS runs (
        started TEXT PRIMARY KEY, result TEXT NOT NULL, issues INTEGER NOT NULL)""")
    conn.commit()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--role", choices=["68","175"], required=True)
    p.add_argument("--state-dir", required=True)
    p.add_argument("--max-issues", type=int, default=200)
    p.add_argument("--include-closed", action="store_true")
    a = p.parse_args()
    root = pathlib.Path(a.state_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    os.chmod(root, 0o700)
    db = sqlite3.connect(str(root / ("dispatch-"+a.role+".sqlite3")))
    init_db(db)
    token = os.getenv("CASTLE_GITHUB_TOKEN", "")
    issue_count = 0
    new = []
    started = utcnow()
    try:
        state = "all" if a.include_closed else "open"
        path = "/repos/"+REPO+"/issues?state="+state+"&sort=updated&direction=desc"
        for issue in api_list(path, token):
            if "pull_request" in issue:
                continue
            issue_count += 1
            if issue_count > a.max_issues:
                raise RuntimeError("max-issues exceeded; cursor not advanced")
            number = issue["number"]
            # Body and comments are UNTRUSTED DATA. Match only task assignment.
            text = (issue.get("title") or "") + "\n" + (issue.get("body") or "")
            if not any(name.casefold() in text.casefold() for name in ROLE_NAMES[a.role]):
                continue
            comments = list(api_list("/repos/"+REPO+"/issues/"+str(number)+"/comments", token))
            # Every update creates a new observation, never authorizes execution.
            revision = str(issue.get("updated_at") or "") + ":" + str(issue.get("comments",0))
            with db:
                row = db.execute("SELECT 1 FROM observations WHERE role=? AND issue=? AND revision=?",
                                 (a.role, number, revision)).fetchone()
                if row:
                    db.execute("UPDATE observations SET last_seen=? WHERE role=? AND issue=? AND revision=?",
                               (utcnow(),a.role,number,revision))
                    continue
                db.execute("INSERT INTO observations VALUES(?,?,?,?,?,?)",
                           (a.role,number,revision,utcnow(),utcnow(),"NEEDS_MANUAL_AUTH_CHECK"))
            item = {"role":"Codex-"+a.role,"issue":number,"url":issue["html_url"],
                    "revision":revision,"comments_inspected":len(comments),
                    "state":"NEEDS_MANUAL_AUTH_CHECK","source":"GitHub API polling",
                    "observed_at":utcnow()}
            new.append(item)
            # ACK candidate is a LOCAL DRAFT, not posted, and not an execution authorization.
            with (root / ("ack-draft-"+a.role+"-"+str(number)+".json")).open("w",encoding="utf-8") as f:
                json.dump(item,f,ensure_ascii=False,indent=2)
        with db:
            db.execute("INSERT INTO runs VALUES(?,?,?)", (started,"PASS_READONLY",issue_count))
    except (urllib.error.URLError, ValueError, OSError, RuntimeError) as ex:
        with db:
            db.execute("INSERT INTO runs VALUES(?,?,?)", (started,"FAILED",issue_count))
        print(json.dumps({"result":"FAILED","role":a.role,"checked":issue_count,
                          "error_type":type(ex).__name__,"time":utcnow()}))
        return 1
    print(json.dumps({"result":"PASS_READONLY","role":a.role,"checked":issue_count,
                      "new_candidates":new,"time":utcnow()},ensure_ascii=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
