# assistant-team: TLDR

A team of native AI coding CLIs (Claude Code, Codex, Gemini CLI, Mistral Vibe,
Antigravity) on one RHEL VM, connected by the Agents Connector broker.

- **2.18.0** (source, not run on AAP): the runtime account commits with the
  CCNG account's global Git `user.name` and `user.email`, read on the VM.
  "Setup Claude agent" must set them first.
- **2.17.0** adds a dedicated MCP CA. Apply the private credential changes
  from 0.14.0 before deployment. The AAP test uses a CA file. Verify system
  trust separately with `list_projects` in a new Codex session. Both live
  checks are pending. See [MCP server for CCNG](README.md#mcp-server-for-ccng).
- **2.15.0** (source, not run on AAP): the runtime account gets the TRA Git
  key and `~/vpfs` (Vault password files, mode 0400), copied from the CCNG
  account on the same VM. Deploy TRA must run first.
- **2.14.0** (source, not run on AAP): no pinned CLI versions, Antigravity
  included. The deployment installs the newest CLIs (npm, PyPI, Antigravity
  update manifest); `team start`/`restart` first build a new image for each
  newer release of the project's CLIs, record it in `conf/cli-versions.json`
  and keep the previous image as a fallback. A failed update warns and the
  team starts on the recorded version; `ASSISTANT_TEAM_NO_UPDATE=1` skips it.
  `./login` copies keep the deployment's versions.
- **2.13.0** (source, not run on AAP): the codex-work login comes from the
  AutoDeploy credential "AutoDeploy - Codex login pool"; the team's slot is
  `assistant_team_codex_login` in the TRA's AutoDeploy CMDB entry (assigned
  on first run, written only when the profile has no login). codex-priv is no
  longer used. Claude models: `claude-opus-5-5` (private CaC).
- **2.12.0** (source, not run on AAP): installs onto a selected, newly
  deployed TRA VM with the marker `vm_assistant_team_allowed`. Deploying the
  use case creates only the AAP objects; "Deploy Assistant Team" (survey
  `tra_vm_name`) stops CCNG, grows the TRA by 4 vCPUs, 12800 MiB and 40G with
  AutoDeploy's "Resize VM (cold)", starts CCNG again, installs, registers the
  MCP server for CCNG's Codex and Claude, and runs the functional test. The
  old team VM path is superseded; its AAP objects remain until retirement.
- **2.11.0** (source, not deployed, images not built yet): the four worker
  images are built on UBI 9 (digest-pinned) with Red Hat RPMs, including
  `ansible-core`, `ansible-lint` and `yamllint`, plus `ripgrep` from EPEL 9;
  image tag `<CLI version>-r1` (image revision). Login profiles use the
  host's Node.js 22 and Python 3.12.
- **2.10.0** (source, not deployed): project config in YAML; a role leads only
  when marked `teamleader: true`; role key `agent_profile` (old JSON configs
  still work).
- **MCP server for CCNG** uses HTTPS on port 8443 and a bearer token.
  Clients can read the discussion, status and summary or send messages
  to a role. The `ansible.mcp` test uses the internal network. CCNG
  uses localhost.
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
- **Deploy** (2.12.0): deploy a new TRA ("Deploy TRA"); run "Deploy defined
  UseCases to AAP" with `assistant_team` (applies the private `aap-content/`
  stage, objects only); then launch "Deploy Assistant Team" with
  `tra_vm_name`. Prerequisite: AutoDeploy stage 70 delivered "Resize VM (cold)".
- **Secrets**: saved logins, the Vertex project and the MCP inputs reach the
  job through the credential "Assistant Team inputs"; SSH uses the Base
  credential "AutoDeploy - Hypervisor SSH", the resize launch
  "AutoDeploy - AAP API", the CMDB "AutoDeploy - CaC repository", the
  codex-work login "AutoDeploy - Codex login pool".
- **Status**: 2.6.0 runs on v49; team `devteam1` (8 custom roles) works.
  Model access is verified only through real team runs.
- **Open decisions**: Git worktrees,
  Vault files in the workspace, shared logins. See the README
  section "Open decisions and next steps".
- **Removal**: "Retire TRA" removes the TRA VM with the team as one unit.

Details: [README.md](README.md). Decisions: [design_decisions_history.md](design_decisions_history.md).
