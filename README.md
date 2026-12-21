# assistant-team

A team of native AI coding CLIs that work together on one RHEL VM: Claude
Code, Codex, Gemini CLI, Mistral Vibe and Antigravity, connected by the
upstream [Agents Connector](https://github.com/Aldenysq/agents-connector)
broker. The operator gives the orchestrator a goal and watches the team
(orchestrator, builder, investigator, challenger) discuss and implement it;
hidden roles (summarizer, observer, private and corporate connector) write
operator-only reports and bridge accounts.

This repository is public: Ansible code with generic defaults and the
application (`app/`). Configuration and secrets are in the private companion
repository `assistant-team-secrets`. Short version: [README.TLDR.md](README.TLDR.md).
Decisions and earlier designs: [design_decisions_history.md](design_decisions_history.md).

## Current state — 2.2.1 (2026-12-21 CET)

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

## Next feature — flexible roles (design)

Teams with their own roles and up to 12 workers: agreed direction and open
points in [docs/flexible-roles-design.md](docs/flexible-roles-design.md).
Not implemented; the application still requires the eight fixed roles.

## Architecture

- **VM**: `assistant-team` on the AutoDeploy hypervisor's internal network,
  in the address range `assistant_team` of the shared AutoDeploy address
  plan. Created by AutoDeploy's shared jobs from the RHEL 9.9 KVM image.
- **Container host**: the runtime account (`ac-agents`) runs rootless Podman
  (certified `podman` role), lingers, has cpu/memory/pids delegated; SELinux
  module `ac_agents_codex` for the Codex sandbox (certified `selinux` role).
- **Images**: one per harness, `localhost/assistant-connector-<claude|codex|gemini|mistral>:<version>`;
  Antigravity runs in the Gemini image.
- **Application** (`app/`, deployed unchanged to `~ac-agents/ac-agents/`):
  the `team` command (`connector-team.py`, `project-team.py`), the
  container hooks, the login helpers. Each project gets eight containers
  started by systemd user units.
- **Login profiles**: eight directories in `model-environments/`
  (claude, codex, gemini, mistral × work, priv), each with a host copy of its
  CLI and `./login`. claude-work and gemini-work use Vertex AI: the
  deployment writes their project, region and models (`.vertex.json`) and
  installs the Google Cloud CLI for the Google login.
- **Roster**: each role uses one profile (private configuration). A profile
  without a role is "tbd": installed, can log in, no container.

### Application boundaries

The eight role names are fixed in `app/routing/connector-team.py`. The private
CaC maps those roles to account profiles; new projects copy that setup.
New role names or a changed roster of an existing project are application
work. Summarizer and observer write operator-only reports. The connector
prompts say that no real connector tools or account credentials are
configured. Subscription exhaustion pauses work without paid API fallback.
A saved login does not prove model entitlement.

## Repository layout

| Path | Content |
|---|---|
| `playbooks/deploy.yml` | install on the existing VM, then the functional test |
| `playbooks/functional-test.yml` | functional test of the deployed software |
| `playbooks/roles/assistant_team/` | installation role: host, images, broker and application, profiles, saved logins |
| `app/` | application code (Python), starter prompts, SELinux module |
| `collections/requirements.yml` | collections of the playbooks |

## Deploy

The project follows the TRA-dev building blocks of the AutoDeploy use case
deployer. All steps run on the target AAP (v49).

1. **VM** (once, shared AutoDeploy jobs): "Define new VM" (hypervisor
   `ahvb`, address range `assistant_team`), "Deploy defined VMs",
   "Configure RHEL OS" with the VM name. Size used: 4 vCPUs, 12800 MiB RAM,
   40 GB disk.
2. **AAP objects and install**: "Deploy defined UseCases to AAP" with use
   case `assistant_team` and the target AAP. The deployer applies the private
   `usecase-infra/` stage (project, inventory "Assistant Team" with the host,
   credential type and credential "Assistant Team inputs", job templates,
   workflow) and then starts the workflow
   **"Deploy External Prerequirements: assistant_team"**. Its single node,
   job template **"Deploy Assistant Team"**, runs `playbooks/deploy.yml`:
   it installs or converges the assistant team, restores the saved logins
   (best effort) and runs the functional test. The job log ends with the
   login report per profile and the roster, then the test result.

Rerun "Deploy Assistant Team" (or the deployer) to converge the installation.
The job uses the existing Base credential "AutoDeploy - Hypervisor SSH" (the
automation account on AutoDeploy VMs); a separate use case repository cannot
read AutoDeploy's shared Vault values, so no copy of that key exists here.

**Removal**: the application lives only inside the VM. AutoDeploy's shared
"Retire VMs" job removes the VM as one unit; no separate uninstaller is
needed. Removing the AAP objects of a use case is deferred in the AutoDeploy
deployer (no implemented removal path yet).

## Demo flow

As the runtime account on the VM (`sudo -iu ac-agents`; `team` is
`~/ac-agents/bin/team`; guide on the VM: `~/ac-agents/README.md`):

1. Logins: `~/ac-agents/bin/team setup --list` shows the saved ones; log in
   the missing profiles of the roster with `./login` in
   `~/ac-agents/model-environments/<profile>/`.
2. `team create-project demo`, write the goal under `[Project]` in
   `~/ac-agents/projects/demo/assistant-prompt.md`.
3. `team start demo`, `team attach demo orchestrator` (Ctrl-B D detaches),
   `team watch -f demo` for the discussion, `team status demo`.
4. Read the reports in `projects/demo/operator-reports/`, `team stop demo`.

## Functional test

`playbooks/functional-test.yml`, last play of every "Deploy Assistant Team"
run and job template "Assistant Team - Functional Test".

- Prerequisites: the deployed VM; inventory group `assistant_team` with host
  variable `assistant_team_user`; the machine credential.
- Command (by hand): `ansible-playbook -i <inventory> playbooks/functional-test.yml`.
- Expected: `team --help` lists the project commands; `team setup --list`
  shows all eight profiles installed; `validate_projects.py` creates two
  disposable projects with dummy harnesses, starts eight containers each,
  checks shared and private mounts, broker messages, the live stream, the
  summarizer report and stop/restart isolation, then removes them. No logins
  and no model calls; a saved login is not tested. Pass/fail is the job
  status.

## Configuration (private repository)

`assistant-team-secrets`, stage `usecase-infra/` (CoP filetree applied by the
deployer):

- host `assistant-team` in inventory "Assistant Team": `ansible_host`,
  `assistant_team_user`, `assistant_team_roles` (roster),
  `assistant_team_vertex_settings` (region and models), `assistant_team_gcloud`;
- credential "Assistant Team inputs" (custom type, extra variables):
  `assistant_team_vertex_project` and `assistant_team_saved_logins`, filled
  from `env_variables.yml` (inline vault, vault ID cac:
  `vaulted_assistant_team_vertex_project`, `vaulted_assistant_team_logins`).

Code constants (CLI versions, download checksums, profile layout) are in
`playbooks/roles/assistant_team/vars/main.yml`: they must match the
application (`VERSIONS` in `app/routing/connector-team.py`).

AAP label: `assistant_team` (user decision 2026-12-13) on the owned job
templates, workflow and inventory.

## Saved logins

Restored on every run where the file does not exist yet; a missing file is
reported, never fatal. Manual refresh after logging in on the VM: as the
runtime account, in `~/ac-agents/model-environments`, collect the files and
encrypt the list into `env_variables.yml` of the private repository:

    for f in claude-work/.config/gcloud/application_default_credentials.json \
             claude-priv/.claude/.credentials.json claude-priv/.claude/.claude.json \
             gemini-work/.config/gcloud/application_default_credentials.json \
             gemini-priv/.gemini/antigravity-cli/antigravity-oauth-token \
             codex-priv/.codex/auth.json codex-work/.codex/auth.json \
             mistral-priv/.vibe/.env mistral-work/.vibe/.env; do
      [ -f "$f" ] && printf -- '- path: %s\n  content: %s\n' "$f" "$(base64 -w0 "$f")"
    done > /dev/shm/logins.yml
    # copy it to the workstation over SSH, then:
    ansible-vault encrypt_string --vault-id cac@<password file> \
      --stdin-name vaulted_assistant_team_logins < logins.yml
    # replace the value in env_variables.yml, delete both plaintext copies,
    # then rerun the deployer so the credential gets the new value

A saved login is not proof of model access (tokens expire).

## Gaps and raw steps

- No module copies files out of an image: `shell` with `podman run … tar | tar`
  (keeps ownership and SELinux labels of the home).
- No module enables lingering: `loginctl` (with `creates`).
- Images are built with `redhat.rhel_system_roles.podman_image`, the module
  of the certified collection's podman role.
- The local workstation has no `redhat.rhel_system_roles`; local syntax checks
  need a stub of that module. The AAP execution environment has the
  collection.

## Deferred work

[TODO.md](TODO.md): rebuild the Node CLI images on UBI 10 (on hold).
