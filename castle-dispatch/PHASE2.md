# Castle Dispatch Phase 2 — gated execution and GitHub report proof

This is a **review-only implementation**. Nothing is installed on Codex-68 or Codex-175 by this PR. Do not replace the running Phase 1 receiver. It does not invoke Codex CLI; the only operation implemented is `host_identity_readonly` (fixed Python platform information). A successful end-to-end dry run and real GitHub post demonstrates a safe action + report loop, **not general autonomous Codex work**.

## Configuration on the target host

The authoritative approval is a local owner-controlled file **outside the cloned repository**, never issue text. The sample below is a format illustration, not a formal authorization:

```json
{
  "role": "68",
  "repository": "jetbomb2012/command",
  "approved_actions": [
    {
      "issue": 123,
      "issue_updated_at": "COPY_EXACT_LATEST_GITHUB_UPDATED_AT_AT_APPROVAL_TIME",
      "operation": "host_identity_readonly"
    }
  ]
}
```

Store a review-approved copy in an isolated private directory, `chmod 600` on Linux. The pinned `issue_updated_at` prevents silent execution after edits to the issue; any change requires a fresh local approval. Do not take an approval decision solely from the GitHub author account or the issue title.

The token may be provided via `CASTLE_GITHUB_WRITE_TOKEN`; if unset, the program reads `~/.config/castle-dispatch/github-write-token` after checking that it is a regular file owned by the current user and unreadable by group/other. The linked repository must have Issues: Read and write; never paste the token in chat or GitHub. **Do not repurpose `castle-gpt` Mattermost tokens.**

## Dry run (no mutation)
```sh
python3 approved_actions.py --role 68 --config /secure/local/approved-actions.json --state-dir /secure/local/dispatch-state
```
This command reads the current GitHub issue to compare revision and checks the trusted action configuration. It prints `DRY_RUN_APPROVED_CONFIG`, `BLOCKED_REVISION_CHANGED`, or another explicit status. It does **not** run the approved operation or write GitHub.

## Apply (requires separate local authorization)
```sh
python3 approved_actions.py --role 68 --config /secure/local/approved-actions.json --state-dir /secure/local/dispatch-state --apply
```
This reads the pinned issue and any existing comments for the unique `castle-dispatch-key`; runs the single predefined operation; records outcome in local SQLite; posts a completion comment on **that same issue**; and records the returned comment URL. If posting fails, it records `POST_UNCERTAIN` for manual reconciliation. SQLite is used as a durable guard but cannot provide atomic exactly-once semantics across a remote GitHub write. This operation is idempotent and intentionally low-risk.

**Do not enable this automatically in the existing hourly timer yet.** First capture the real read/execute/comment logs, a comment URL, and a second run demonstrating `ALREADY_POSTED`. Once audited, an extension can add a separately authenticated structured task envelope, a Codex CLI adapter with scoped permissions, and a re-approved dedicated systemd service.

## Acceptance
1. Local test config is explicit, protected, role-specific, revision-pinned.
2. Dry-run does not execute or post.
3. Apply produces redacted host identity data and the issue comment URL, using real GitHub authentication.
4. Second apply does not duplicate the comment.
5. Reject changed revision, unknown operation, wrong role, missing token and closed issue.
6. Verify local SQLite evidence and compare GitHub comment author with the authorized bot identity.
7. Only after these tests, design the Codex CLI runner; NO acceptance of actual autonomous Codex work until genuine CLI execution evidence is recorded.

## Rollback
The Phase 1 hourly receiver remains untouched. Do not enable a scheduled Phase 2 service. Remove only the **isolated** Phase 2 config and state after backing up evidence and revoking its GitHub credential. Never touch the existing receiver SQLite, systemd timer or historical issue comments.
