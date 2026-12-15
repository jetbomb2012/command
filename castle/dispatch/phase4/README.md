# Castle Dispatch Phase 4 — candidate safety gate (review only)
Linked: #16, #24. Phase3 fixed Runner/Reporter was independently verified, including GitHub POSTED then ALREADY_POSTED. This phase **does not** claim Codex-generated code or unattended operation.
- `candidate_gate.py`: deliberately limited AST validator for a single `summarize_issues(records)` Python function; no execution.
- `execute()` always refuses with `BLOCKED_OS_SANDBOX_NOT_IMPLEMENTED`. AST restrictions **are not a security sandbox**. No shell, Codex CLI, model auth or GitHub write token is invoked.
- This branch is review only. Do not enable systemd or merge into live receiver. Prior direct Codex tool execution had auth.json readability risk; a privileged tool executor must be separated from model credentials before unattended use.
- Test: `cd castle/dispatch/phase4 && python3 -m unittest -v test_candidate_gate.py`.
Completion requires verified isolation, genuine Codex model-generated source, independent runner execution of three cases, authenticated reporter with deduplication, scheduled unattended restart/recovery proof.
