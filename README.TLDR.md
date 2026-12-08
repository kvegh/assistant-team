# assistant-team: TLDR

- What: Claude Code, Codex, Gemini CLI, Mistral Vibe and Antigravity as one
  team on a RHEL 9.9 VM, linked by the Agents Connector broker; operator
  command `team`.
- Deploy: AutoDeploy use case deployer, use case "Assistant team". Its infra
  node runs `playbooks/aap-infra.yml`: VM (shared role `rhel_vm`, address
  .40), rootless Podman, one image per harness, broker and application,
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
