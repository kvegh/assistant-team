# assistant-team

A team of native AI coding CLIs that work together on one RHEL VM: Claude
Code, Codex, Gemini CLI, Mistral Vibe and Antigravity, connected by the
upstream [Agents Connector](https://github.com/Aldenysq/agents-connector)
broker. Each project (team) defines its own roles (1–12) in a YAML config.
The operator gives the team leader (the role marked `teamleader: true`, if
any) or a role of choice a goal and watches the visible
roles discuss and implement it; the optional hidden roles summarizer and
observer write operator-only reports.

This repository is public: Ansible code with generic defaults and the
application (`app/`). Configuration and secrets are in the private companion
repository `assistant-team-secrets`. Short version: [README.TLDR.md](README.TLDR.md).
Decisions and earlier designs: [design_decisions_history.md](design_decisions_history.md).

## Current state — 2.18.0 source (2027-01-02 CET)

**Source 2.18.0** (Git author identity, user decision 2027-01-02): the
runtime account commits with the same global Git `user.name` and
`user.email` as the CCNG account. The deployment reads them from the CCNG
account on the VM ("Setup Claude agent" sets them) and fails with a clear
message when they are missing. No repository holds the values. Uses
`community.general` 13.5.0 (new requirement). Ansible syntax check passed
with stub modules; not run on AAP yet.

**Source 2.17.0** uses a dedicated certificate authority (CA) for MCP.
Update the private "Assistant Team inputs" credential type and credential
from configuration 0.14.0 before running the new playbook with MCP enabled.
Local certificate and credential checks passed. The AAP upgrade, RHEL trust
refresh and a new Codex session still need live verification.

**Source 2.16.0:** no guest firewall by design (user decision 2026-12-23:
"internal networks and disconnected network VMs should have no firewall at
all. The hypervisor firewall protects."). The role no longer opens the MCP
port in firewalld; AutoDeploy's "Configure RHEL OS" stops and disables
firewalld on the TRA.

**Source 2.15.0:** Antigravity (`gemini-priv`) starts with `--mode=auto`, so every
profile starts in automatic mode.

**Deployed and verified on `tra-dev-v57`: 2.15.1** (Job 417 — Deploy
Assistant Team on AAP v57, 2026-12-23 12:37–12:58 CET, `failed=0`,
tra-dev-v57 ok=165 changed=27). The run restored codex-work from pool slot 3,
started the MCP server, copied its certificate to the trust directory, registered it for CCNG's
Codex (block) and Claude (entry already present, unchanged), and the
`ansible.mcp` smoke test listed all five tools. Not yet verified: a CCNG
session calling the tools (only new sessions read the entry) and Codex's
acceptance of the certificate. A later check found that the system trust
bundle did not trust the self-signed server certificate.

**Operating state (user, 2026-12-23):** the only running assistant team is
`devteam1` on `tra-dev-v57` (installed by "Deploy Assistant Team" on a TRA,
with the MCP server). All other assistant teams on all hypervisors are
stopped. The former team VM `assistant-team` on `ahvb` is retired (Job 234 —
Retire VMs, 2026-12-23), and the use case `assistant_team` is removed from AAP
v49 (Job 245 — Retire AAP UseCases; the CMDB lists it only for aap27-v57).

**Source 2.15.0** (GitHub key and Vault password files, user decision
2026-12-23): the runtime account gets the TRA Git key, the GitHub host key
and SSH routing, and the Vault password files in `~/vpfs` (mode `0400`).
The deployment copies them on the VM from the CCNG account, where "Setup
Claude agent" (use case `tra`) installed them. No repository holds a second
copy. YAML parse and Ansible syntax check passed; not run on AAP yet.

**Source 2.14.0** (newest CLIs, user decisions 2026-12-23): no CLI version
is pinned any more, Antigravity included. The deployment installs the newest
release of every CLI, and `team start`/`team restart` update the CLIs of the
project's roles first: a newer release gets a new image, the previous image
stays as a fallback. See [CLI versions and updates](#cli-versions-and-updates).
Python compile, YAML parse, Ansible syntax check, a local evaluation of the
version lookups and the local checks of `validate_cli_versions.py` passed;
not run on AAP, no image built with these versions yet.

**Source 2.13.0** (Codex login from the pool, user decisions 2026-12-23):
the team's codex-work profile gets its login from the AutoDeploy credential
"AutoDeploy - Codex login pool". The AutoDeploy CMDB records the team's slot
as `assistant_team_codex_login` in the TRA entry; see
[Codex login from the pool](#codex-login-from-the-pool). codex-priv is no
longer used: the version 1 builder default and the test sample use
codex-work; the profile itself stays installed. The private CaC sets the
Claude models to `claude-opus-5-5`. Ansible syntax check, Python compile and
a local evaluation of the slot rule passed; not run on AAP.

**Source 2.12.0** (TRA target): the assistant team installs onto a selected,
newly deployed TRA VM. Deploying the use case creates only the AAP objects;
"Deploy Assistant Team" is started by hand with the TRA name. It stops CCNG,
grows the TRA with the AutoDeploy job "Resize VM (cold)", installs the team
and its MCP server, registers the MCP server for CCNG's Codex and Claude, and
runs the functional test. See [Deploy](#deploy). Ansible syntax check and YAML
parse passed. First AAP run of 2.12.0 on a TRA: install succeeded, the
functional test failed on a stale JSON read of the YAML project config
(fixed in 2.12.1). The second deploy run failed in the SELinux system role
because interpreter discovery picked the Python 3.12 the role installs (fixed
in 2.12.2). The third run failed in the native idle check: Node crashed in the
Gemini image without its ICU data (fixed in 2.12.3, image revision r2), and `team destroy` left the
test project behind (fixed in 2.12.4). The fourth run passed the idle check;
the MCP smoke test could not connect because firewalld blocked the port
(fixed in 2.12.5; rerun pending). The former team VM path (inventory
"Assistant Team", host `assistant-team`) is superseded; its AAP objects and
the VM remain until a separate retirement decision.

**Source 2.11.0** (images): the four harness images are built on UBI 9 with
Red Hat packages and contain the workers' development tools (`ansible-core`,
`ansible-lint`, `yamllint`) and `ripgrep` (EPEL 9); image tags carry an image
revision (`<CLI version>-r2` since 2.12.3). The login profiles use the host's Node.js 22
and Python 3.12 (RPMs); the portable Python download is gone. Python compile,
YAML parse and Ansible syntax check passed; **no image has been built yet**
(the first build on the target proves the subscription access of the rootless
build). **Source 2.10.0** (application): the project config is YAML; a role
leads only when marked `teamleader: true` (no implicit lead); the role key is
`agent_profile` (old JSON configs and `profile` still read). **Source
2.7.x–2.9.0** adds the [MCP server for CCNG](#mcp-server-for-ccng) and
prepares the move onto a new TRA VM. Nothing of 2.7.0–2.12.0 is deployed.

**Deployed and verified on v49: 2.6.0** (Job 214 — Deploy Assistant Team, 2026-12-21
22:15–22:25 CET, `failed=0`): lifecycle test and real-CLI idle test passed for
Claude, Gemini, Codex and Mistral. Team `devteam1` (8 custom roles) runs on the
VM. Model access is verified only through the user's own team runs.

Version history since 2.3.0 (details: [decision history](design_decisions_history.md)):
- 2.3.x: flexible roles and worker count (JSON map, first role leads); stop
  locking the runtime account password.
- 2.4.x: real-CLI fixes (details below), automatic approval mode for all
  workers, Codex reviewer conversation ignored when a team stops.
- 2.5.x: `team watch` shows a colored header and closing line per message.
- 2.6.0: the header and closing line show the send time (Austrian time).
- 2.7.x–2.9.0 (source): MCP server for CCNG; 2.9.0: localhost and internal network, `ansible.mcp` smoke test.
- 2.10.0 (source): YAML project config, marked team leader (`teamleader: true`), key `agent_profile`.
- 2.11.0 (source): UBI 9 images with `ansible-core`, `ansible-lint`, `yamllint`, `ripgrep`; image revision in the tag; profiles on host Node.js 22 and Python 3.12.
- 2.12.0 (source): install onto a marked TRA VM with a cold resize (`tra_vm_name`); use case deployment creates AAP objects only; MCP connection for CCNG's Codex and Claude.
- 2.12.1: the lifecycle test reads the default project config as YAML (it was still read as JSON since 2.10.0).
- 2.12.2: the install play pins the RHEL platform Python, so reruns work after the role installed Python 3.12.
- 2.12.3: the Node.js harness images include `nodejs-full-i18n` (image revision r2); without it the Gemini CLI crashed at start.
- 2.12.4: `team destroy` also removes the read-only plugin directories of Mistral Vibe.
- 2.12.5: the role opens the MCP port in the TRA's firewalld.
- 2.12.6: team configuration reference (`docs/team-config.md`).
- 2.13.0 (source): codex-work login from the AutoDeploy Codex login pool (slot in the AutoDeploy CMDB); codex-priv no longer a default.
- 2.14.0 (source): no pinned CLI versions; the deployment installs the newest CLIs and `team start` updates them (new image per release, previous image kept).
- 2.15.0 (source): the runtime account gets the GitHub SSH key and `~/vpfs` (Vault password files, mode 0400), copied from the CCNG account on the same VM.
- 2.16.0 (source): the MCP port opening of 2.12.5 is removed; the TRA has no guest firewall (AutoDeploy "Configure RHEL OS" stops firewalld).
- 2.17.0 (source) adds separate MCP CA and server certificates for HTTPS.
- 2.18.0 (source): the runtime account gets the CCNG account's global Git author identity (`user.name`, `user.email`).

### Open decisions and next steps (2026-12-22)

| Topic | State | Next step |
|---|---|---|
| Run assistant-team on a TRA VM, cold resize | **implemented in source 2.12.0** (user decisions 2026-12-22); not run on AAP | deploy a new TRA (marker), apply the use case, run "Deploy Assistant Team" with `tra_vm_name`; retiring the old team VM and its AAP objects is a separate later user decision (no move of `devteam1`) |
| MCP server on the VM for CCNG | 2.15.1 passed the AAP tool check. Source 2.17.0 uses a dedicated CA for HTTPS. | Verify the AAP test and a new CCNG Codex session after deployment. |
| Development tools for workers (`ansible-core`, `ansible-lint`, `yamllint`) | **implemented in source 2.11.0** (user decisions 2026-12-22: Red Hat RPMs in UBI 9 images, `ripgrep` from EPEL 9); workers install extras in their own home or the project workspace | first image build on the target (not built yet) |
| Git work in the shared workspace | proposal: one `git worktree` per worker, so a branch change does not affect the others | user decision |
| Vault password files and the secrets repository in the project workspace | not provided; workers report this as a blocker | user decision (all visible workers would see the passwords) |
| Shared login per account profile | proposal in [docs/flexible-roles-design.md](docs/flexible-roles-design.md) | user decision; until then avoid two roles on one Codex/Claude-account profile |
| Containers ignore SIGTERM (10 s per stop) | known small issue (the `team destroy` failure is fixed in 2.12.4) | fix when convenient |

### Real-CLI fixes in 2.4.x
- **Resource limits**: Codex role containers have `--memory=3072m`, all
  others `--memory=1200m` (was 768m for all), plus `--cpus=1`,
  `--pids-limit=256`, a read-only root file system and `/tmp` tmpfs 128m.
  Codex 0.160.1 was OOM-killed at 768m (~770 MB at start) and at 1200m
  (~1.2 GB while working); Claude roles use ~70–230 MB. Codex runs without
  plugins (no start-up download) and without sub-agents
  (`features.multi_agent=false`). A stopped container that was created with other
  limits is recreated on the next start; a running one keeps its limits until
  the project is stopped and started.
- **Codex plugins off**: Codex starts with `-c features.plugins=false`. Codex
  0.160.1 otherwise syncs the OpenAI curated plugin marketplace and remote
  plugin bundles at every start (the likely cause of ~500 MB traffic and the
  memory peak; inferred from the Codex source, not measured live). Team roles
  use only the connector MCP server.
- **Gemini resume**: a Gemini session is resumed only when it holds a real
  turn. Gemini 0.63 writes a metadata-only session file at start; resuming it
  failed with "No previous sessions found for this project" (exit 42).
- **Clean exit**: when a native CLI exits with status 0 by itself (Claude
  Code self-restart after a model change), the pane relaunches it once with
  the current resume arguments. Other exits stay visible.
- **Automatic approval** (user decision 2026-12-21): Claude
  `--permission-mode auto` (classifier review); Codex keeps the offline
  `workspace-write` sandbox and `on-request`, with
  `approvals_reviewer="auto_review"` (reviewer subagent); Gemini
  `--approval-mode=yolo` and Mistral Vibe `--auto-approve` (plain
  auto-approval, no reviewer in these versions); Antigravity
  `--mode=auto` (reviewed automatic mode since 1.3.5; adopted in 2.15.0, user
  decision 2026-12-23: all profiles start in automatic mode). Since 2.14.0 the
  team runs the newest CLIs; these flags were checked with the versions named
  here, and a later release can change their behavior.
- **`team status`** shows the native CLI state per running role
  (`native: running`, `exited (status N)`, `killed (signal N)`,
  `no session`); old role files not in the config are listed on one line.
- **UTF-8**: containers get `LANG=C.UTF-8`; `team attach` uses `tmux -u`.

Known issues:

- The Codex auto-reviewer can approve sandbox escalations, including
  network access for a command (for example `git clone`), without a human.
  The user accepted this on 2026-12-21.
- Why Claude Code 2.1.292 exited with status 0 after its restart message is
  not confirmed; the relaunch handles the symptom.
- A clean `/exit` in a pane is also relaunched once.

### Earlier state — 2.3.0


Source **2.3.0** adds **flexible roles** (application feature): every project
has its own ordered roles in `projects/<name>/project.<name>.config`; the
first role is the lead. Implemented in source and checked locally (Python
compile, pure-Python checks, Ansible syntax check). **Not yet deployed**; the
extended functional test has not run. Details below ("Roles") and in
[docs/flexible-roles-design.md](docs/flexible-roles-design.md).

### Earlier state — 2.2.1

Source **2.2.0** installs onto an **existing** VM. AutoDeploy owns the VM;
this project no longer creates, shuts down or retires it. The former
`playbooks/aap-infra.yml` became `playbooks/deploy.yml` (install, then the
functional test). The VM creation, VM setup and lifecycle-receipt code,
`shutdown.yml`, `retire.yml` and the receipt tests were removed. The
application in `app/` is unchanged. Patch **2.2.1** removes the last unused
receipt task from the functional test.

**Deployed and verified on v49 (2026-12-21 CET)** with source 2.2.0
(project revision `acdb843`) and private companion 0.6.0:

- Job 113 — Deploy defined UseCases to AAP (`assistant_team` → `aap27-v49`):
  successful, 08:18–08:32 CET.
- Workflow job 117 — Deploy External Prerequirements: assistant_team and
  Job 118 — Deploy Assistant Team: successful, 08:21–08:32 CET
  (`ok=110 changed=52 failed=0`).
- Functional test passed: `team --help`, all eight login profiles installed,
  two disposable projects with dummy harnesses through their lifecycle.
- Saved logins present for claude-work, claude-priv, gemini-work,
  gemini-priv, codex-priv and mistral-priv; codex-work and mistral-work have
  none. The test makes no model calls: **model access is unverified**.
- Second run, Job 120 — Deploy Assistant Team (2.2.1, 08:35–08:42 CET):
  successful, `ok=104 changed=4 failed=0`, functional test passed. Changes:
  three come from the certified `redhat.rhel_system_roles.selinux` role
  (temporary directory, module file copy, cleanup on every module load;
  accepted, not project code), and one from the version files (`VERSION`,
  `build-info.json`) because 2.2.0 → 2.2.1. A run without a version change
  is expected to report only the three role changes.

## Roles

Full reference of the team configuration (all keys, limits, errors,
examples): [docs/team-config.md](docs/team-config.md).

```yaml
version: 2
project: demo
roles:
  teamleader:
    agent_profile: claude-work
    teamleader: true
  builder: codex-work
  reviewer: gemini-work
  summarizer: claude-work
  observer: claude-work
```

- The project config is YAML (since 2.10.0; user decision 2026-12-22). Older
  JSON configs are still read (JSON is valid YAML), and so is the key
  `profile` of older configs.
- `roles` maps role name to login profile, in order; 1 to 12 roles. A role is
  either the short form `builder: codex-work` or a mapping with
  `agent_profile` and optional `teamleader` and `visible`.
- **Team leader**: the role marked `teamleader: true` receives the goal,
  routes and bounds the work (user decision 2026-12-22). At most one, and it
  must be a visible worker. Without a mark the team has no leader: the
  operator addresses roles directly (for example with `team attach` or the
  MCP `send_message`), and the roles agree on work among themselves.
- `summarizer` and `observer` are reserved, optional hidden report roles
  (Claude profile required).
- Every other role is a visible worker. `visible: false` makes a hidden worker
  (shared workspace, not in the discussion).
- Role names: lowercase letters, digits and inner hyphens, at most 19
  characters, unique. Profiles: the eight installed ones, enabled in
  `conf/environment.conf`.
- Each role needs its `[Role: Name]` section in `assistant-prompt.md`.
- Change roles only while the project is stopped; `team start` refuses while
  a changed or removed role still runs.
- `team create-project` writes the default team above. Version 1 configs (the
  former eight fixed roles) keep working, without a team leader; the two
  former connector roles (placeholders without tools) are skipped, and their
  prompt sections are ignored.
- Open (proposal only): a shared login per account profile, so that several
  roles can use one rotating login (Codex). See the design document.

## Architecture

- **VM** (since 2.12.0): a TRA VM `tra-<flavour>-vNN` of the TRA use case
  (ai-dev-environment), with the AutoDeploy marker `vm_assistant_team_allowed`,
  grown by 4 vCPUs, 12800 MiB and 40G for the team. CCNG runs on the same VM.
  Before 2.12.0: the separate VM `assistant-team` (address range
  `assistant_team`), superseded; it and its AAP objects remain until a
  separate retirement decision.
- **Container host**: the runtime account (`ac-agents`; the deployment does not
  set or lock its password) runs rootless Podman
  (certified `podman` role), lingers, has cpu/memory/pids delegated; SELinux
  module `ac_agents_codex` for the Codex sandbox (certified `selinux` role).
- **Images**: one per harness, `localhost/assistant-connector-<claude|codex|gemini|mistral>:<version>-<revision>`;
  Antigravity (gemini-priv) is not in an image: its binary from
  `model-environments/gemini-priv/.install/antigravity/<version>/` is mounted
  read-only into the Gemini image. Built with the newest CLI release at
  deployment time and again by `team start` for newer releases (see
  [CLI versions and updates](#cli-versions-and-updates)), on the
  host, in the runtime account's rootless store, from UBI 9
  (`registry.access.redhat.com/ubi9/ubi:9.9`, pinned by digest; user decision
  2026-12-22). Red Hat packages come through the host's subscription: Node.js
  22 (AppStream module stream) or Python 3.12, `git-core`, `tmux`, `python3`
  (3.9, runs the connector hooks), `procps-ng`, and the development tools
  `ansible-core`, `ansible-lint`, `yamllint` from the AAP 2.7 repository;
  `ripgrep` from EPEL 9. The CLI comes from npm (`--prefix /usr/local`) or
  PyPI (Vibe). Same runtime contract as before: user `agent` (UID/GID 1000),
  `HOME=/home/agent`, working directory `/workspace`. The image revision
  (`r1` = first UBI 9 build) rises with every Containerfile or base image
  change, so each change builds new images once; stopped role containers
  with an older image (or an older Antigravity binary) are recreated on the
  next start, running ones keep their image until the project restarts.
- **Application** (`app/`, deployed unchanged to `~ac-agents/ac-agents/`):
  the `team` command (`connector-team.py`, `project-team.py`), the
  container hooks, the login helpers. Each project gets one container per
  role, started by systemd user units.
- **Login profiles**: eight directories in `model-environments/`
  (claude, codex, gemini, mistral × work, priv), each with a host copy of its
  CLI and `./login`. The copy is in `.install/<version>/` with the version
  of the last deployment; it can lag behind the team images, which `team
  start` updates, and serves only `./login` (since 2.14.0). Claude, Codex and Gemini are copied out of their images
  (`/usr/local/lib/node_modules/...`); Codex and Gemini run with the host's
  `/usr/bin/node` (`nodejs:22/common`, the stream of the images). Vibe is
  installed with pip into a Python 3.12 venv in the profile's `.install/<version>/`
  (host `python3.12`); the connector writes Vibe's configuration with
  `/usr/bin/python3.12`. claude-work and gemini-work use Vertex AI: the
  deployment writes their project, region and models (`.vertex.json`) and
  installs the Google Cloud CLI for the Google login.
- **Roles**: per project in its config (see "Roles"); not part of the
  deployment configuration.

### CLI versions and updates

User decisions 2026-12-23: all CLIs update themselves at team start, through
a host-side update before the roles start; no CLI version is pinned, also not
Antigravity. The UBI 9 base image stays pinned by digest.

- **Sources** (the same at deployment and at `team start`): the npm registry
  (`https://registry.npmjs.org/<package>/latest`) for Claude Code
  (`@anthropic-ai/claude-code`), Codex (`@openai/codex`) and the Gemini CLI
  (`@google/gemini-cli`); PyPI (`https://pypi.org/pypi/mistral-vibe/json`)
  for Mistral Vibe; for Antigravity the update manifest
  `https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json`
  (version, download URL with build number, SHA-512). That manifest is the
  address the Antigravity CLI's own updater uses (base URL and the pattern
  `<base>/manifests/<os>_<arch>.json` in the strings of the 1.3.1 and 1.6.3
  binaries); Google does not document it, so it can change without notice.
- **Deployment** (`tasks/versions.yml`): looks up the newest versions, builds
  those images (`tasks/images.yml`), installs the login copies and Antigravity
  (`tasks/profiles.yml`), and writes two files for the application:
  `~/ac-agents/conf/cli-versions.json` (version per CLI the team runs, mode
  0600) and `~/ac-agents/agent-connector/build/build-manifest.json` (base
  image digest, image revision, build directory, package, registry,
  Containerfile and command per image, the version sources).
- **`team start` / `team restart`** (`app/routing/cli-versions.py`, after the
  authentication check): for the CLIs of the project's roles (gemini-priv
  roles: Gemini image and Antigravity) it asks the source (10 s timeout). For
  a newer release it runs `podman build` as the runtime account with the
  arguments of `tasks/images.yml` (prints progress; some minutes per image),
  checks `<cli> --version` in the new image, records the version
  atomically, and removes older tags of that image except the previous one
  (the fallback; tags still used by containers stay). Antigravity: download
  from the manifest's address (only `storage.googleapis.com/antigravity-public/`),
  SHA-512 check, unpack to `gemini-priv/.install/antigravity/<version>/`; older
  versions are removed except the previous one and the login copy's version.
  Then the roles start on the recorded versions; stopped containers with an
  older image or Antigravity binary are recreated.
- **Failure**: any lookup, build, check or download failure prints a
  `WARNING` line and the team starts with the recorded version; an update
  never blocks a start. `team launch NAME ROLE` does not update.
- **Opt-out**: `ASSISTANT_TEAM_NO_UPDATE=1 team start NAME`. The functional
  tests (`validate_projects.py`, `validate_native_idle.py`) set it, so they
  test the deployed images.
- **In-container updaters stay off** (read-only root file system; updates
  come from the host build): Claude `DISABLE_AUTOUPDATER=1`, Codex
  `check_for_update_on_startup=false`, Antigravity
  `AGY_CLI_DISABLE_AUTO_UPDATE=true`.
- **Integrity**: npm and PyPI packages are checked by npm and pip against the
  registry's own integrity hashes (TLS to the registry). Antigravity is
  checked against the SHA-512 of its manifest, which comes over HTTPS from
  Google's update service, not from an independent signature: integrity
  rests on HTTPS to Google. No release is reviewed before it runs: a broken
  or changed release reaches the team at the next start (then: stop, and
  start with the previous image by hand, see below).
- **Going back by hand**: set the version in `conf/cli-versions.json` to the
  previous one (its image tag still exists), then
  `ASSISTANT_TEAM_NO_UPDATE=1 team restart NAME`.
- **Login copies** (`model-environments/<profile>/.install/<version>/`):
  installed by the deployment only; they keep its versions.
- **Local check**: `python3 app/routing/validate_cli_versions.py` (version
  comparison, state file, update fallbacks; no network, no Podman).

### Application boundaries

Roles and their profiles are project data, edited by the operator. The
application writes each role's profile directory from the project config.
Summarizer and observer write operator-only reports. Subscription exhaustion
pauses work without paid API fallback. A saved login does not prove model
entitlement. Two roles that use the same rotating account login (Codex) can
invalidate each other's copy (see the design document).

## MCP server for CCNG

An MCP server on the VM lets CCNG workers read the team discussion and send
messages (user decisions 2026-12-22). Code: `app/mcp/team-mcp-server.py`;
installation: `playbooks/roles/assistant_team/tasks/mcp.yml`.

- **Transport**: MCP streamable HTTP on port 8443, path `/mcp`, stateless,
  JSON responses, on all addresses of the TRA host: `https://127.0.0.1:8443/mcp`
  for CCNG workers on the same host, the internal address for the
  `ansible.mcp` smoke test from AAP. No plain HTTP, also not on localhost
  (user decisions 2026-12-22). The TRA has no guest firewall by design
  (user decision 2026-12-23); the hypervisor firewall protects the internal
  network, TLS and the bearer token protect the port.
- **TLS** uses a dedicated self-signed CA (`CA:TRUE`). Clients trust its
  certificate. The server presents a certificate signed by that CA
  (`CA:FALSE`, `serverAuth`). Its subject alternative names must cover
  `127.0.0.1`, `localhost` and each internal address that AAP uses as
  `ansible_host`. Keep the CA signing key out of the deployment.
- **Login**: every request needs `Authorization: Bearer <token>`; without it
  the server answers HTTP 401. One shared token (at least 32 characters).
- **Tools**:
  - `list_projects`: output of `team list-projects`;
  - `status(project)`: output of `team status`;
  - `messages(project, limit=50, after_id=0)`: discussion messages from the
    project database, read-only (`after_id` reads only newer ones);
  - `summary(project)`: `operator-reports/SUMMARY.md` of the summarizer;
  - `send_message(project, role, text)`: a broker message from sender `ccng`
    to one visible role of a running project, which wakes the role. Roles
    cannot send a direct reply to `ccng` (the gateway allows messages only
    between roles); CCNG reads the answers with `messages`.
  - Later (not implemented): an `ask` tool to an information role.
- **Runtime**: systemd user unit `assistant-team-mcp.service` of the runtime
  account; Python 3.12 (AppStream) with its own environment in
  `~/ac-agents/mcp/venv`. Token, certificate and key are in
  `~/ac-agents/mcp/private/` (mode 0600).
- **Inputs** (credential "Assistant Team inputs", values Vault-encrypted in
  the private repository): `assistant_team_mcp_token`,
  `assistant_team_mcp_ca_certificate`, `assistant_team_mcp_certificate`
  and `assistant_team_mcp_key`. The certificates and server key use PEM.
  The credential sets `SSL_CERT_FILE` to the CA file for the AAP job.
  An empty token skips MCP installation and client registration.
- **Dependencies**: `app/mcp/requirements.txt` pins the direct dependency
  `mcp==2.4.0`; pip resolves the transitive packages within the SDK's ranges.
  Agent choice: the workstation has no pip and no Python 3.11+, so a full lock
  file is written after the first installation from the installed versions.
- **Summary scope**: the summarizer and observer read only messages between
  roles, so `summary` does not include messages from `ccng`; `messages` does.
- **CCNG client side** (`tasks/ccng.yml`, only with a token): the
  role replaces the old server certificate with the CA certificate at
  `/etc/pki/ca-trust/source/anchors/assistant-team-mcp.crt`
  (`update-ca-trust extract`; Codex uses the system store, Claude on a TRA
  reads the system bundle through `NODE_EXTRA_CA_CERTS`). Codex: a managed
  block `# BEGIN/END assistant-team MCP` with `[mcp_servers.assistant_team]`
  (URL `https://127.0.0.1:8443/mcp`, bearer header) in
  `~ccng/ccng-wd/codex/config.toml`. Claude: user-scope connection
  `assistant_team` with `claude mcp add-json --scope user`
  (`CLAUDE_CONFIG_DIR=~ccng/ccng-wd/claude`), only when missing or different.
  Account and paths are role defaults (`assistant_team_ccng_*`). New CCNG
  sessions read the entries; running sessions keep their configuration.
- **Removal**: the server and the CCNG entries live only on the TRA VM;
  "Retire TRA" removes the VM. Open gaps: setting the token empty later does
  not stop or remove an installed server or the CCNG entries; there is no
  removal of the team alone from a TRA that stays.

**Why custom code**: no Ansible module or existing tool serves the team
discussion over MCP. The server is a thin layer over the existing `team`
command, the project database (read-only) and the broker socket. The SDK's
own bearer authentication expects an OAuth authorization server; a small
token check in front of the app is used instead.

**Functional test** (`playbooks/functional-test.yml`, last plays, `ansible.mcp`
1.1.1 from the automation node over the internal network): TLS with the
CA file, bearer token, the five tools, `list_projects`,
then `status` and the last 5 messages of every running project, and the
refusal of `send_message` for an unknown project. **Not covered**: a real
`send_message` (it would write into a team's discussion), `summary`, the HTTP
401 answer without a token (`ansible.mcp` always sends the token; no `uri`
calls by user decision) and the localhost path of the CCNG workers.
Prerequisite: `ansible.mcp` and `ansible.utils` in the target AAP's hub
(AutoDeploy Base list).

After an authorized deployment, also open a new Codex session on the VM.
Call `assistant_team.list_projects` over the registered loopback URL. Expect
a project list or an empty result without a TLS error. The AAP test uses
its own CA file, so it cannot establish that the VM trusts the CA.

## Repository layout

| Path | Content |
|---|---|
| `playbooks/deploy.yml` | check the TRA, cold resize, install on the TRA, then the functional test |
| `playbooks/functional-test.yml` | functional test of the deployed software |
| `playbooks/roles/assistant_team/` | installation role: host, images, broker and application, profiles, saved logins |
| `app/` | application code (Python), starter prompts, SELinux module, MCP server (`app/mcp/`) |
| `collections/requirements.yml` | collections of the playbooks |

## Deploy

Since 2.12.0 (user decisions 2026-12-22) the assistant team runs on a newly
deployed TRA VM. All steps run on the target AAP.

Prerequisites:
- AutoDeploy Base with the job **"Resize VM (cold)"** (delivered by stage
  70) and the credentials "AutoDeploy - Hypervisor SSH" and
  "AutoDeploy - AAP API";
- a TRA deployed with "Deploy TRA" (use case `tra`) **after** AutoDeploy
  introduced the marker: its inventory entry has
  `vm_assistant_team_allowed: true`. Older TRAs do not qualify;
- enough free hypervisor memory for 12800 MiB more (the resize job checks it);
- the Base credentials "AutoDeploy - CaC repository" (reads and writes the
  AutoDeploy CMDB) and "AutoDeploy - Codex login pool" with a filled, free
  slot (since 2.13.0);
- "Setup Claude agent" (workflow "Deploy TRA") completed for this TRA
  (since 2.15.0): it installs the TRA Git key and `~/vpfs` for the CCNG
  account, and this deployment copies them. Since 2.18.0 it must also have
  set the CCNG account's global Git `user.name` and `user.email`. Without them the deployment
  fails at the copy step (after the resize) with a message that names the
  missing files.

Steps:

1. **AAP objects**: "Deploy defined UseCases to AAP" with use case
   `assistant_team` and the target AAP. The deployer applies the private
   `aap-content/` stage (project, credential type and credential
   "Assistant Team inputs", job templates, label). It creates objects only;
   it starts no installation.
2. **Install**: launch **"Deploy Assistant Team"** with the survey answer
   `tra_vm_name` (exact AutoDeploy inventory name, for example
   `tra-dev-v57`). `playbooks/deploy.yml`:
   1. requires a name `tra-<flavour>-vNN` that exists in the inventory "AutoDeploy" and
      carries the marker;
   2. reads or assigns the team's Codex login slot in the AutoDeploy CMDB
      ([Codex login from the pool](#codex-login-from-the-pool)); this runs
      before the resize, so a missing slot fails without stopping CCNG;
   3. plans the size: the TRA's own size from its inventory entry (`vm`:
      `vcpus`, `memory_mib`, `disk_size`) plus `assistant_team_vm_size` in
      `roles/assistant_team/vars/main.yml` (4 vCPUs, 12800 MiB, 40G). A dev or
      aiops TRA (2, 8192, 20G) becomes 6 vCPUs, 20992 MiB, 60G. The first run
      stores this target in `/etc/assistant-team-vm-size.json` on the VM;
      later runs reuse it, because the inventory entry then holds the grown
      size;
   4. when the inventory entry differs from the target: stops CCNG cleanly
      (system unit `command-center-ng.service`, `User=ccng`), launches
      "Resize VM (cold)" through the AAP API (`ansible.controller.job_launch`)
      and waits for its success (shutdown, grow, start, root file system
      grown, size recorded in AutoDeploy Git), waits for SSH and starts CCNG
      again (`state: started`; the boot already starts an enabled CCNG). When
      the size already matches, CCNG is not touched;
   5. copies the TRA Git key (`~/.ssh/id_tra_git`, mode `0600`), the
      GitHub host key and the Vault password files (`~/vpfs/*`, mode `0400`)
      from the CCNG account (`assistant_team_ccng_user`) to the runtime
      account and routes GitHub SSH through the key; gives the runtime
      account the CCNG account's global Git `user.name` and `user.email`
      (since 2.18.0, user decision 2027-01-02)
      (`roles/assistant_team/tasks/tra_secrets.yml`; user decision
      2026-12-23, one source for the secrets);
      installs or converges the assistant team, writes the codex-work login
      from the pool slot when the profile has none, restores the saved logins
      (best effort), installs the MCP server and registers it for CCNG's
      Codex and Claude;
   6. runs the functional test. The job log ends with the login report per
      profile, then the test result.

Rerun "Deploy Assistant Team" with the same TRA to converge the installation;
it does not resize again. The job uses the Base credentials
"AutoDeploy - Hypervisor SSH" (automation account on AutoDeploy VMs),
"AutoDeploy - AAP API" (launches the resize job), "AutoDeploy - CaC
repository" (CMDB) and "AutoDeploy - Codex login pool"; a separate use case
repository cannot read AutoDeploy's shared Vault values, so no copy of these
keys exists here.

**Former team VM path (superseded)**: before 2.12.0 the use case deployment
applied `usecase-infra/` and started "Deploy External Prerequirements:
assistant_team" for the separate VM `assistant-team`. The workflow is
removed from the CaC. The inventory "Assistant Team", its host and group
remain in the private CaC, and the VM still exists, until a separate
retirement decision; no job template uses them. An AAP that already has the
workflow keeps it until it is deleted there (the deployer does not remove
objects).

**Removal**: the application lives only inside the TRA VM. "Retire TRA"
(use case `tra`) removes the VM as one unit. Not implemented: removing only
the team from a TRA that stays, or shrinking the VM again. Removing the AAP
objects of a use case is deferred in the AutoDeploy deployer (no implemented
removal path yet).

## Demo flow

As the runtime account on the VM (`sudo -iu ac-agents`; `team` is
`~/ac-agents/bin/team`; guide on the VM: `~/ac-agents/README.md`):

1. Logins: `~/ac-agents/bin/team setup --list` shows the saved ones; log in
   the missing profiles that the project's roles use with `./login` in
   `~/ac-agents/model-environments/<profile>/`.
2. `team create-project demo`; optionally edit the roles (YAML) in
   `~/ac-agents/projects/demo/project.demo.config` (with a matching
   `[Role: Name]` section each); write the goal under `[Project]` in
   `~/ac-agents/projects/demo/assistant-prompt.md`. The default team uses
   codex-work, whose login comes from the AutoDeploy Codex login pool.
3. `team start demo`, `team attach demo teamleader` (Ctrl-B D detaches),
   `team watch -f demo` for the discussion (each message has a colored
   header and closing line with the send time (Austrian time, CET/CEST)
   and `sender -> receiver`; `-N` counts messages,
   not lines), `team status demo`.
4. Read the reports in `projects/demo/operator-reports/`, `team stop demo`.

## Functional test

`playbooks/functional-test.yml`, last play of every "Deploy Assistant Team"
run and job template "Assistant Team - Functional Test".

- Prerequisites: the deployed TRA VM; `tra_vm_name` (survey) and
  `assistant_team_user` (job template variable); the machine credential.
  "Assistant Team - Functional Test" uses the inventory "AutoDeploy" like
  "Deploy Assistant Team".
- Command (by hand): `ansible-playbook -i <inventory> -e tra_vm_name=<TRA> -e assistant_team_user=<account> playbooks/functional-test.yml`.
- Expected: `team --help` lists the project commands; `team setup --list`
  shows all eight profiles installed; the runtime account authenticates to
  GitHub over SSH, has a global Git `user.name` and `user.email` and has
  Vault password files in `~/vpfs` with mode `0400`;
  `validate_projects.py` checks that a
  broken config names its file and that a version 1 config is read with
  orchestrator as lead (without starting it), then creates two disposable
  projects with dummy harnesses — the default team and a custom roster with a
  hidden worker — starts one container per role, checks broker registration
  of the visible roles, the roster text, shared and private mounts, broker
  messages, the live stream, the summarizer report and stop/restart
  isolation, then removes them. No logins and no model calls.
- `validate_native_idle.py` (about 3 minutes; skip with
  `assistant_team_test_native_idle=false`): one disposable project with one
  role per vendor that has saved credentials (others are skipped with a
  `SKIP` line) is started and launched through `team`, with the real CLIs,
  limits and launch flags. No prompt is sent. After 150 s every role must show
  `native: running` in `team status`; then the project and its copied
  credentials are removed. It does not verify model access. Pass/fail is the
  job status.

## Configuration (private repository)

`assistant-team-secrets`, stage `aap-content/` (CoP filetree applied by the
deployer; objects only):

- job templates "Deploy Assistant Team" and "Assistant Team - Functional
  Test": inventory "AutoDeploy", survey `tra_vm_name`, extra variables
  `assistant_team_user`, `assistant_team_vertex_settings` (region and models)
  and `assistant_team_gcloud` (before 2.12.0 these were group variables of
  the inventory "Assistant Team"), `cac_repository` and `cac_repository_ref`
  (AutoDeploy CaC with the CMDB, filled by the deployer); credentials
  "AutoDeploy - CaC repository" and "AutoDeploy - Codex login pool" (Base,
  since 2.13.0);
- credential "Assistant Team inputs" (custom type, extra variables):
  `assistant_team_vertex_project`, `assistant_team_saved_logins` and the MCP
  inputs, filled from `env_variables.yml` (inline vault, vault ID cac).
- The CCNG account and paths on the TRA are role defaults
  (`assistant_team_ccng_*`, matching the TRA use case: `ccng`,
  `~/ccng-wd/codex`, `~/ccng-wd/claude`).

Code constants (version sources, image revision, base image, download
checksums, profile layout) are in `playbooks/roles/assistant_team/vars/main.yml`.
No CLI version is pinned (since 2.14.0). Raise `assistant_team_image_revision`
with every change of a Containerfile or the base image; the application reads
the revision from the build manifest.

AAP label: `assistant_team` (user decision 2026-12-13) on the owned job
templates and the kept inventory "Assistant Team".

## Saved logins

Restored on every run where the file does not exist yet; a missing file is
reported, never fatal. Manual refresh after logging in on the VM: as the
runtime account, in `~/ac-agents/model-environments`, collect the files and
encrypt the list into `env_variables.yml` of the private repository:

    for f in claude-work/.config/gcloud/application_default_credentials.json \
             claude-priv/.claude/.credentials.json claude-priv/.claude/.claude.json \
             gemini-work/.config/gcloud/application_default_credentials.json \
             gemini-priv/.gemini/antigravity-cli/antigravity-oauth-token \
             mistral-priv/.vibe/.env mistral-work/.vibe/.env; do
      [ -f "$f" ] && printf -- '- path: %s\n  content: %s\n' "$f" "$(base64 -w0 "$f")"
    done > /dev/shm/logins.yml
    # copy it to the workstation over SSH, then:
    ansible-vault encrypt_string --vault-id cac@<password file> \
      --stdin-name vaulted_assistant_team_logins < logins.yml
    # replace the value in env_variables.yml, delete both plaintext copies,
    # then rerun the deployer so the credential gets the new value

A saved login is not proof of model access (tokens expire). Codex logins
are not saved logins (since 2.13.0): codex-work comes from the pool (below),
codex-priv is not used.

### Codex login from the pool

Since 2.13.0 (user decisions 2026-12-23). The AutoDeploy credential
"AutoDeploy - Codex login pool" holds codex-work (work account) logins in the
slots `codex_auth_1` … `codex_auth_3` and injects them as
`codex_login_pool_codex_auth_<n>`. All slots in `codex_login_slots`
(AutoDeploy inventory) are assignable. The AutoDeploy CMDB (`cmdb_state.yml`)
records the consumer of each slot: CCNG on a TRA as `ccng_codex_login` (TRA use
case), the assistant team on that TRA as `assistant_team_codex_login`. One
slot serves one consumer only: copies of a Codex login in concurrent use
invalidate each other (rotating refresh token).

`roles/assistant_team/tasks/codex_slot.yml` (play "Choose the Codex login
slot of the team"):
- reads the CMDB and its blob SHA through the GitHub contents API;
- keeps the TRA entry's `assistant_team_codex_login`; without one it takes
  the first slot of `codex_login_slots` that no VM uses under either key and
  writes the key into the CMDB (commit with the blob SHA, so a concurrent
  change fails instead of being overwritten);
- fails when the TRA has no CMDB entry, a slot is used twice, no slot is
  free or the chosen slot is empty.

The role then writes the slot's login to
`model-environments/codex-work/.codex/auth.json` (mode 0600) **only when the
file does not exist**. Codex refreshes the file itself, so a pool copy never
replaces a newer login. To give the team a new login: delete that file on the
VM (or change the slot in the CMDB and delete it), then rerun "Deploy
Assistant Team". Retiring the TRA removes its CMDB entry and so frees the slot.

## Gaps and raw steps

- No module copies files out of an image: `shell` with `podman run … tar | tar`
  (keeps ownership and SELinux labels of the home).
- No module enables lingering: `loginctl` (with `creates`).
- No module reads or writes a file in a private GitHub repository: the
  AutoDeploy CMDB is read and written with `ansible.builtin.uri` (GitHub
  contents API, blob SHA), as in the TRA use case.
- No module refreshes the RHEL trust store: `update-ca-trust extract`
  (handler, only after the MCP trust anchor changes).
- No module manages Claude's user-scope MCP list: `claude mcp remove` /
  `claude mcp add-json`, only when the entry is missing or different.
- The cold resize runs in AutoDeploy's job "Resize VM (cold)", launched with
  the certified `ansible.controller.job_launch`; this project does not touch
  the hypervisor.
- Images are built with `redhat.rhel_system_roles.podman_image`, the module
  of the certified collection's podman role.
- The local workstation has no `redhat.rhel_system_roles`; local syntax checks
  need a stub of that module. The AAP execution environment has the
  collection.
- The UBI 9 build relies on the host's subscription (Simple Content Access;
  `/usr/share/containers/mounts.conf` maps the entitlement and `redhat.repo`
  into the build; the AAP repository is enabled per build with
  `--enablerepo`). Checked read-only on the VM, **not yet proven by a real
  rootless build**.
- `ripgrep` is not in RHEL: the images install `epel-release` from the
  Fedora EPEL URL, then `ripgrep` (signed by the EPEL key).
- Old image tags: `team start` removes all but the current and the previous
  tag of an image it updates; tags from deployments and of images that no
  start updated stay (disk space); remove them by hand with
  `podman image prune -a` when no project uses them.
- Profile CLI copies are created only when missing, one `.install/<version>/`
  per release since 2.14.0. Older versions and the layout before 2.14.0
  (`.install/lib`, `.install/bin`) stay until removed by hand.
- No module reads release metadata of npm, PyPI or the Antigravity update
  service: `ansible.builtin.uri` (read-only GET) in `tasks/versions.yml`.
- `team start` builds images with `podman build` from Python, not with the
  certified module: the application runs outside Ansible.

## Deferred work

[TODO.md](TODO.md): UBI 10 as a later base (future option).
