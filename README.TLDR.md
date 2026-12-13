# assistant-team: TLDR

Project-label metadata patch: public **2.0.2**, private **0.5.1**. The selected
AAP label is `assistant_team`; owned inventory metadata now declares it alongside
the already-labelled templates. Live application is a separate verified step.
See [label scope](README.md#project-labels--source-202).

Working inventory-reader correction: **2.0.1**, paired with private
**0.5.0** and AutoDeploy's standard Git inventory. Native core 2.20.10
reader checks passed; this does not establish a new deployed application test.
See [reader compatibility](README.md#autodeploy-standard-inventory-reader--2026-12-12-1749-cet-source-preparation).

Published code: **2.0.0**; private configuration: **0.3.0**. The recorded deployed
model-free functional test passed on 2026-12-09; real model access is unverified.
The approved generic lifecycle handoff is locally prepared, absent from current
published refs, and needs reconciliation before integration. Read
[Published state and continuation](README.md#published-state-and-continuation--2026-12-11-cet).

- What: Claude Code, Codex, Gemini CLI, Mistral Vibe and Antigravity as one
  team on a RHEL 9.9 VM, linked by the Agents Connector broker; operator
  command `team`.
- Deploy: AutoDeploy use case deployer, use case "Assistant team". Its infra
  node runs `playbooks/aap-infra.yml`: VM (shared role `rhel_vm`, private
  settings), rootless Podman, one image per harness, broker and application,
  eight login profiles, saved logins (best effort), functional test.
- Config: private `assistant-team-secrets` (`aap-infra/` VM, roster, Vertex;
  `env_variables.yml` saved logins and Vertex project, inline vault ID cac;
  `aap-content/` AAP objects).
- Job templates: Assistant Team - Functional Test, - Shutdown VM, - Retire VM.
- Demo, as `ac-agents` on the VM: `team setup --list`, `./login` in missing
  profiles, `team create-project demo`, goal into
  `projects/demo/assistant-prompt.md`, `team start demo`,
  `team attach demo orchestrator`, `team watch -f demo`, `team stop demo`.
- Test: `playbooks/functional-test.yml` (team command, eight profiles,
  two dummy-harness projects end to end; no logins, no model calls).
- Logins refresh: manual, README "Saved logins".
