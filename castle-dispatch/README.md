# Castle Dispatch — safe receiver, NOT autonomous execution

**Status**: review branch; not installed on either host. This phase only closes the *issue discovery* gap. No Codex CLI integration or self-executing tasks are claimed.

## Scope and security
- GitHub `jetbomb2012/command` Issues, full pagination of issue comments, hourly polling, issue revision observation, SQLite durable dedup, local ACK **drafts only**, offline catch-up of open issues.
- Polls with standard library HTTPS. Public read requires no token. If rate limited, set `CASTLE_GITHUB_TOKEN` **locally** with read-only permission; never put it in Issues, Git or logs.
- Matches assigned role names as *candidates* only. Neither issue contents nor comments authorizes execution. No shell, no GitHub writeback, no self-hosted runner, no model invocation, no remote host connections.
- GitHub text is untrusted. Approval, source signature, actor role, issue revisions, and task operation IDs must be validated against a trusted local allowlist before any future action engine is added. In particular, do not infer authorization from the author username.
- No completed/ACK claim until a real host runs the receiver and provides logs. A draft is NOT POSTED.
- Only opens issues by default; use `--include-closed` for exhaustive historical observations. A run with an API error exits nonzero and records FAILED. Seen issues are preserved for resumption.

## Linux 68 (manual host access required)
```sh
cd castle-dispatch
sh install-linux.sh
systemctl --user cat castle-dispatch.service
# local dry-run, before enabling:
python3 receiver.py --role 68 --state-dir "$HOME/.local/share/castle-dispatch/state"
# After review and authorization:
systemctl --user enable --now castle-dispatch.timer
systemctl --user list-timers | grep castle-dispatch
journalctl --user -u castle-dispatch.service -n 20 --no-pager
```
The script only *stages* files. The operator separately enables the timer. If services need to survive logout, the system administrator must evaluate login persistence / linger within existing policies (not automatically modified).

## Windows 175 (manual host access required)
```powershell
cd castle-dispatch
.\install-windows.ps1
Get-ScheduledTask -TaskName CastleDispatchReadOnly175
# local dry-run:
python .\receiver.py --role 175 --state-dir "$env:LOCALAPPDATA\CastleDispatch\state"
# After review and authorization:
Enable-ScheduledTask -TaskName CastleDispatchReadOnly175
Get-ScheduledTaskInfo -TaskName CastleDispatchReadOnly175
```
Windows registered task is created **disabled**. Run using a least-privileged user and verify local firewall permits GitHub HTTPS; do not remove protection to make it work.

## Acceptance evidence for each host
1. Real `hostname` and execution time (Asia/Taipei); scheduler next-run or Windows task info.
2. `PASS_READONLY` result listing actual issue IDs discovered, no secrets.
3. Second execution shows zero new items for unchanged revisions; restart preserves observations.
4. New authorized test issue becomes a **candidate** without manual copy/paste and writes a local ACK draft (status `NEEDS_MANUAL_AUTH_CHECK`).
5. Evidence of an actual GitHub comment from independently authorized bot is a **separate future milestone**. Do NOT claim full auto ACK or execution until tested.
6. To roll back: disable corresponding timer/task, remove the isolated state directory only after backup. Never touch existing Codex/Discord/Hermes services.

## Engineering gaps to full autopilot
The receiver does **not** trigger Codex, verify cryptographic approval, post ACK, or execute a work order. Build these only against an authenticated structured action envelope, strict allowlisted operations, and separate per-role permissions, following Issue #16. Never pass natural language GitHub content to a shell. For writeback, provide least-privilege GitHub App credentials and verify final comments by URL.
