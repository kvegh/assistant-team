# assistant-team: TLDR

A team of native AI coding CLIs (Claude Code, Codex, Gemini CLI, Mistral Vibe,
Antigravity) on one RHEL VM, connected by the Agents Connector broker.

- **2.4.0** (source, not yet deployed): Codex containers 3 GiB, others 1200m;
  Codex plugins and sub-agents off (OOM); Gemini resumes only sessions with a turn; a clean native
  exit is relaunched once; all workers start in automatic approval mode
  (Claude auto, Codex auto-review, Gemini yolo, Vibe auto-approve);
  `team status` shows the native CLI state; UTF-8 in tmux; new idle test of
  the real CLIs.
- **2.3.0** (source, not yet deployed): flexible roles. Each project has its
  own roles in `projects/<name>/project.<name>.config` (role → profile, 1–12,
  first role = lead; optional hidden `summarizer`/`observer`; hidden workers
  via `{"profile": ..., "visible": false}`). Version 1 configs keep working.
  Shared logins for rotating account profiles: proposal only.
- **2.2.0** installs onto an existing VM that AutoDeploy owns. Playbook
  `playbooks/deploy.yml`: install, then the functional test. The project's own
  VM creation, shutdown, retire and receipt code is removed. `app/` is unchanged.
- **Deploy**: create the VM with the shared AutoDeploy jobs (Define new VM,
  Deploy defined VMs, Configure RHEL OS), then run "Deploy defined UseCases to
  AAP" with `assistant_team`. It applies the private `usecase-infra/` stage and
  starts "Deploy External Prerequirements: assistant_team" → "Deploy Assistant Team".
- **Secrets**: saved logins and the Vertex project reach the job through the
  credential "Assistant Team inputs"; SSH uses the Base credential
  "AutoDeploy - Hypervisor SSH".
- **Status**: deployed on v49 on 2026-12-21 (Job 118 — Deploy Assistant Team,
  successful); the functional test passed. Model access is unverified (no
  model calls in the test). 2.2.1 removes one unused test task.
- **Removal**: AutoDeploy's shared "Retire VMs" removes the VM as one unit.

Details: [README.md](README.md). Decisions: [design_decisions_history.md](design_decisions_history.md).
