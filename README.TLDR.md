# assistant-team: TLDR

A team of native AI coding CLIs (Claude Code, Codex, Gemini CLI, Mistral Vibe,
Antigravity) on one RHEL VM, connected by the Agents Connector broker.

- **2.11.0** (source, not deployed, images not built yet): the four worker
  images are built on UBI 9 (digest-pinned) with Red Hat RPMs, including
  `ansible-core`, `ansible-lint` and `yamllint`, plus `ripgrep` from EPEL 9;
  image tag `<CLI version>-r1` (image revision). Login profiles use the
  host's Node.js 22 and Python 3.12.
- **2.10.0** (source, not deployed): project config in YAML; a role leads only
  when marked `teamleader: true`; role key `agent_profile` (old JSON configs
  still work).
- **2.9.0** (source, not deployed): MCP server for CCNG on port 8443 (HTTPS,
  self-signed certificate, bearer token) on localhost and the internal
  network: read the discussion, status and summary, send messages to a
  role; smoke test with `ansible.mcp`. Moving onto a new TRA VM with a cold
  resize (decided, in progress).
- **2.6.0** (deployed and verified on v49, 2026-12-21, Job 214): `team watch`
  shows a colored header and closing line with send time (Austrian time) and
  `sender -> receiver` for each message (2.5.x/2.6.0).
- **2.4.x** (deployed): Codex containers 3 GiB, others 1200m;
  Codex plugins and sub-agents off (OOM); Gemini resumes only sessions with a turn; a clean native
  exit is relaunched once; all workers start in automatic approval mode
  (Claude auto, Codex auto-review, Gemini yolo, Vibe auto-approve);
  `team status` shows the native CLI state; UTF-8 in tmux; new idle test of
  the real CLIs.
- **2.3.x** (deployed): flexible roles. Each project has its
  own roles in `projects/<name>/project.<name>.config` (role → profile, 1–12,
  since 2.10.0 a marked team leader instead of the first role; optional
  hidden `summarizer`/`observer`; hidden workers via `visible: false`).
  Version 1 configs keep working.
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
- **Status**: 2.6.0 runs on v49; team `devteam1` (8 custom roles) works.
  Model access is verified only through real team runs.
- **Open decisions**: Git worktrees,
  Vault files in the workspace, shared logins. See the README
  section "Open decisions and next steps".
- **Removal**: AutoDeploy's shared "Retire VMs" removes the VM as one unit.

Details: [README.md](README.md). Decisions: [design_decisions_history.md](design_decisions_history.md).
