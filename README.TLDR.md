# assistant-team: TLDR

A team of native AI coding CLIs (Claude Code, Codex, Gemini CLI, Mistral Vibe,
Antigravity) on one RHEL VM, connected by the Agents Connector broker.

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
- **Status**: VM exists and is updated on v49; catalog entry is live on v49.
  Live deployment of 2.2.0 is not yet verified.
- **Removal**: AutoDeploy's shared "Retire VMs" removes the VM as one unit.

Details: [README.md](README.md). Decisions: [design_decisions_history.md](design_decisions_history.md).
