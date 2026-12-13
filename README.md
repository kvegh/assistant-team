# assistant-team

Published documentation patch **2.1.1** restores the explicitly deferred UBI 10
image rebuild in [TODO.md](TODO.md). Commit
`6bc88837ab3532af52bec14e62c0fe4557121a76` was independently matched on remote
main. The current application, image bases and deployment behavior are unchanged;
the verified **2.1.0** functional source checkpoint follows.

Functional source checkpoint **2.1.0** added deployment lifecycle receipts and shared VM consumer
evidence. Implementation `f502f50e9d9f2aa22506261cc77b205858b8f884` was independently verified on remote main.
Live deployment/removal acceptance remains unverified. The application in `app/`
is unchanged. Earlier version and test checkpoints below retain their dates.

## Shared VM consumers across AAP instances

The user approved one shared, whole-file Vault-encrypted VM consumer registry in
private AutoDeploy CaC, alongside its per-AAP records. Consumers are exact
AAP-instance/project pairs. A deployment-created VM is retired only after its
last consumer releases it; its original creation evidence remains provenance,
not per-project ownership. Reused/pre-existing VMs do not become deployment-created
when another use case references them.

This producer reads the actual libvirt capabilities host UUID as `provider_uuid`
and the exact domain UUID. Its `created_vms` and `referenced_vms` lists contain the
full verified VM record: provider/domain UUIDs, name, OS/IP, top-level disk, NIC
network/MAC/IP and any earlier inventory-host receipts. A reference is a separate
consumer record, not just a provider/domain pair or a new creation claim.
Assistant emits it for a proven new guest or exact owned rerun; an unknown
pre-existing guest still stops before bootstrap. Provider aliases, addresses,
names and credentials do not establish provider identity. The current producer's
BIOS qualification and firmware hold are described below.

AutoDeploy retains the whole guest while another AAP-instance/project consumer
needs it and verifies its recorded presence. Only the last consumer can retire a
proven deployment-created VM, including its later workload data and snapshots.
Pre-existing references, separate workload-created resources and shared backend
or base images retain their existing preservation boundaries. A consumer is
released only after the shared runner verifies the selected outcome.

The shared runner intentionally holds removal when a VM must remain present and
the deployment also has outside-VM effects or reversal hooks without sharing-aware
proof. It stops before quiesce/cleanup rather than skipping a reversal or disabling
a retained guest's dependencies. This Assistant installer currently emits empty
`external_effects` and `hooks`: its application effects are inside the VM, so it
needs no separate application uninstaller or external reversal hook.

The existing native libvirt collection does not expose host capabilities UUID;
a bounded read-only `virsh capabilities` supplies that missing observation. No
new helper, dependency, service, CMDB or credential source is selected. The
approved decision was recorded before producer changes. Publication and live
acceptance remain separate outcomes.

Four affected native provider/reference cases passed in **68.217s** on
ansible-core **2.20.10** / Python **3.12.15**: creation, owned repeat, provider
mismatch and nil identity. The earlier 12-test receipt result below predates
provider tracking; no new full-suite result is claimed. Receipt-aware tests need
the matching shared XML/provider guard and the existing EE `lxml` runtime. No
dependency was installed. These isolated fixtures establish no live provider
read, cross-AAP retirement or deployed removal result. General shared-object
versioning remains deferred.


## Deployment-only removal receipts

The approved **Remove UseCase from AAP** workflow removes only effects of
Deploy UseCase. For this project, the application and its installed packages,
images and configuration are inside the deployment-created VM. AutoDeploy's
exact-identity VM retirement removes that guest, its top-level disk and its DHCP
reservation; the pre-existing network and base image remain shared prerequisites.
The inspected installer makes no DNS, proxy or other host changes outside the
guest and these generic VM resources. This statement covers the current source,
not uninspected manual changes or a live deployment.

The user clarified that a deployment-created VM is retired as a **complete unit**:
its later workload data and snapshots are volatile and are removed with it.
Pre-existing VMs and separate resources created later by workload jobs remain
outside this removal scope. This does not authorize deleting shared backend/base
images or unknown storage; exact VM and storage identity guards still apply.

The tracked deployment path receives protected current/prior receipt JSON files
from AutoDeploy. It must reject an unknown pre-existing guest **before** the
installer changes it. An owned rerun requires the prior creation receipt and
matching domain UUID, top-level disk, network, MAC and IP. A name or AAP label is
not creation evidence. A missing previously recorded guest or orphan disk/DHCP
reservation needs reconciliation, not automatic adoption or rebuild.

Native Ansible tasks capture only actual successful creation facts and preserve
the earliest before state across owned reruns. The receipt stays incomplete until
VM/application deployment and the existing model-free functional test finish.
An interrupted deployment retains incomplete evidence; it does not become a
removal permission. Untracked direct deployment keeps its existing behavior.
This adds no application change, provider login, model call, new credential source
or live deletion authorization. Real deployment/removal acceptance remains
unperformed.

Tracked runs require both `usecase_infra_receipt_file` and
`usecase_infra_previous_receipt_file`: existing sibling mode-0600 JSON files in
the caller's private job scratch. The outer AutoDeploy runner encrypts this
receipt in its per-instance state; credentials are not embedded in this public
repository. Supplying neither file retains ordinary direct-deployment behavior.
Use matching AutoDeploy source exposing the existing `rhel_vm` role and the
`libvirt_vm` read-only creation-receipt guard on `ANSIBLE_ROLES_PATH`.

Before a fresh guest, the native guard checks the domain name, exact target disk,
static DHCP name/MAC/IP and current leases on the selected network. The current
shared RHEL provisioning path is qualified here for BIOS guests. An unexpected
firmware/NVRAM file lacks a before-creation proof and leaves the deployment
incomplete before application changes; it is not guessed safe to delete. An
owned rerun checks the exact recorded identities before convergence. Completion
also checks both live and persistent domain definitions through the shared
read-only guard. Its `virsh dumpxml --inactive` call fills the pinned
community.libvirt 2.4.0 module's missing inactive-XML option; it performs no change.

Focused native fixtures use existing Python/Ansible tooling, the selected CaC
EE and a matching public AutoDeploy checkout:

```sh
AUTODEPLOY_SOURCE_DIR=/path/to/aap-autodeploy-configascode \
  python3 -m unittest discover -s tests -p test_deployment_receipt.py -v
```

They exercise the shipped create-play control, receipt tasks and shared identity
guard, substituting only libvirt/provisioning and guest-application effects.
They cover fresh/owned/untracked paths, collisions, partial creation, failed
functional checks and later identity drift. All **12 tests passed in 166.373s**
on the existing CaC EE, ansible-core **2.20.10** / Python **3.12.15**. The four new
native task files passed focused offline production-profile strict lint with zero
failures/warnings using existing lint 26.8/core 2.16 tooling. Full deployment
syntax against the required `redhat.rhel_system_roles` **1.120.5** remains
unverified: the only inspected local system-role cache is **1.23.0**. No
collection was installed or substituted as acceptance evidence.

Missing tools/source produce skips, not acceptance. These fixtures do not
establish a deployed application or live retirement result. The maintained
[deployed functional test](#functional-test) remains the required application
check after an authorized real deployment.


## Project labels — source 2.0.2

The user selected `assistant_team` as this project's AAP label on 2026-12-13.
Use it on all owned job templates, workflow job templates, inventories and
schedules where those objects exist. Existing active template definitions already
use this label; the private companion now also declares it on its
1 owned inventory. Supersede older project labels on editable objects without changing
workload behavior, inventory values, schedule timing or enabled state. Historical
job records and archived configuration remain historical evidence.

Inventory `labels` lists are declarative metadata: the pinned certified inventory
module does not expose that association. The coordinated AutoDeploy label-association
step must consume those lists; a standalone CoP inventory apply alone does not
apply them. This source update creates no missing AAP objects or schedules.

Label-patch source checkpoint: public **2.0.2**, private **0.5.1**; its label
behavior remains included in public **2.1.0**.
Actual target selections, label application and readback results are recorded
separately in the private companion. No live label application or workload execution is claimed
by this source preparation. See the [decision history](design_decisions_history.md)
for the approved scope and verification limits.


## AutoDeploy standard inventory reader — 2026-12-12 17:49 CET source preparation

Source **2.0.1** introduced the shared AutoDeploy configuration reader from the
standard private inventory's `all.vars`, replacing the former CoP inventory
object selector; it remains included in **2.1.0**. That checkpoint used private
companion **0.5.0** and AutoDeploy's Git-inventory migration together; the private
infra input supplies the relative path. No copy of shared network/account/key
settings is introduced. Existing secret handling and VM decisions are preserved;
the earlier generic lifecycle proposal remains dated historical evidence below.

The actual production include/read tasks passed in the cached AAP EE
(ansible-core 2.20.10, Python 3.12.15) against the full migrated AutoDeploy
inventory and a fixture with an unrelated undefined runtime-only template:
selected values are read without prematurely rendering unrelated templates.
An older local core 2.16 eagerly templates that scenario and is not the selected
runtime. No remote connection, live deployment, new dependency or application
change was part of these source checks. Publication and deployed functional
acceptance remain separate. Existing functional procedures below still apply
after an authorized deployment; historic results do not prove this revision.

A team of native AI coding CLIs that work together on one RHEL VM: Claude
Code, Codex, Gemini CLI, Mistral Vibe and Antigravity, connected by the
upstream [Agents Connector](https://github.com/Aldenysq/agents-connector)
broker. The operator gives the orchestrator a goal and watches the team
(orchestrator, builder, investigator, challenger) discuss and implement it;
hidden roles (summarizer, observer, private and corporate connector) write
operator-only reports and bridge accounts.

This repository is public: Ansible code with generic defaults and the
application. Configuration and secrets are in the private companion
repository `assistant-team-secrets`. Short version: [README.TLDR.md](README.TLDR.md).

Full deployment-playbook syntax validation remains incomplete: the existing
local collection set cannot resolve the unchanged
`redhat.rhel_system_roles.podman_image` task in
`playbooks/roles/assistant_team/tasks/images.yml`. No collection was installed,
module replaced or deployment behavior changed to work around that tooling gap.
The changed shared-input tasks themselves passed in the target EE as described
above.


## Published state and continuation — 2026-12-11 CET

At the 2026-12-11 checkpoint, SSH `main` contained deployment source **2.0.0**, through
[`76051765266d5a883457668b1e53704a7e3fe27c`](https://github.com/kvegh/assistant-team/commit/76051765266d5a883457668b1e53704a7e3fe27c).
The matching private `main` then contained **0.3.0**, through
`b5f7f3c8f59eb75ce03648e47bdc8a4192484aaa`. That documentation-only update did
not advance those code/configuration versions. The Ansible-only rewrite retained
the application unchanged in `app/`; it was not a formal application review.

The recorded 2026-12-09 deployment and deployed functional test passed by
03:56 CET after correcting AutoDeploy's nested infra connection to local. That
verified the workflow below with dummy harnesses, not current provider logins,
model entitlement or autonomous model-backed collaboration. That review did not
independently reread installed source; its live state was unknown. At that
checkpoint, a later closed task's 2.1.0/0.4.0 publication claim conflicted with the
reviewed remote refs and was not accepted as publication evidence.

Start a fresh agent with this README, [decision history](design_decisions_history.md),
current private companion, and AutoDeploy's current public/private repositories.
IaC plus those documents and established protected credentials are the recovery
baseline. Old chat backups, an old Beads database and a shared Dolt service are
not knowledge prerequisites. Beads retains live ownership and holds; recorded
historical authority does not transfer operational permission. No fresh-agent
recreation was run by this documentation change.

### Approved lifecycle direction; pending source integration

This is the historical 2026-12-11 proposal and publication discrepancy. Its
locally prepared version number does not establish publication or describe the
current **2.1.0** receipt implementation above.

The user selected AutoDeploy's shared generic VM lifecycle on 2026-12-09:
per-OS deployment, one "AutoDeploy - Shutdown VMs" and one
"AutoDeploy - Retire VMs". Shutdown escalates from guest shutdown to ACPI and
power-off; retire unregisters reachable RHEL guests, then removes only selected
VM resources and matching runtime inventory/DHCP/DNS entries, preserving Git CaC
for redeployment. Availability of a template is not permission to run it.

At that checkpoint, published 2.0.0 still had its older project-owned shutdown and
retire playbooks. A locally prepared 2.1.0 draft removed those two playbooks, updated the
Ansible requirements/infra comment and uses the generic jobs. The paired private
0.4.0 change marks the two old templates and hypervisor inventory host absent,
retains the functional-test template, and registers
`vm_variables: {rhel: [assistant_team_infra_vm]}` in the owning AutoDeploy catalog.
Those contracts described the intended handoff without depending on local files.
The shared owner documents its
[generic VM job templates](https://github.com/kvegh/aap-autodeploy-configascode/blob/b7bf2291989609b372d8bb156da9e7d9c4400cea/README.md#generic-vm-job-templates);
the use-case deployer supplies the current shared `rhel_vm` role.

The local prepared public/private commits are respectively
`63a02191f7ebe440f26d030cdf8883f9c9d3d29b` and
`3659acb7874096450ac2e0067f8c75259c32c44b`. Inspection at that checkpoint did not
find them on the published branches/tags. This historical evidence grants no
authority to resume a draft, answer an old approval or claim current publication.
The reason for the discrepancy was unknown. Current delivery evidence belongs
to the source qualifications above and the coordinated publication record.

### Application boundaries

The eight role names remain fixed in `app/routing/connector-team.py`. The private
CaC maps those roles to account profiles, and new projects copy that setup;
arbitrary new role names or a changed existing-project roster are application
work, outside the Ansible-only rewrite. The user's desired dynamic role design
is not established by a templated deployment roster. A profile marked `tbd`
remains installed for login but starts no container until used by a role.

Summarizer and observer read supplied team discussion privately and write
operator-only reports. Private/corporate connector prompts explicitly say no
real connector tools or account credentials are configured. Their role names
and prompt text do not establish enforced service access or a working Slack
integration. The current runtime is the Agents Connector SQLite/IPC broker,
not the separate AAP Intelligent Assistant's vendor Llama Stack/RAG service.
Preserve addressed messaging, private account separation and fixed wake notices;
message bodies remain in authenticated IPC. Subscription exhaustion pauses work
without automatic paid API fallback. Do not infer entitlement from a saved login.

Historical auth-transfer/recovery jobs, isolation release and old runtime Vault
stacks were removed by the lean rewrite; earlier successful tests of them in
Git history do not describe the 2.0.0 path. Likewise, the older deferred UBI10
image experiment and shared-provisioning clarification do not authorize a new
image build or resume held implementation. Review current source before
transferring any old plan; this pass adopts no replacement runtime or new tool.

## Architecture

- **VM**: `assistant-team` on the AutoDeploy hypervisor's internal network,
  built by AutoDeploy's shared role `rhel_vm` from the RHEL 9.9 KVM guest
  image (fixed address and DHCP reservation, registered, updated).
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

## Repository layout

| Path | Content |
|---|---|
| `playbooks/aap-infra.yml` | deployment: VM + installation + functional test (AutoDeploy infra node) |
| `playbooks/roles/assistant_team/` | installation role: host, images, broker and application, profiles, saved logins |
| `playbooks/functional-test.yml` | functional test of the deployed software |
| `playbooks/shutdown.yml`, `playbooks/retire.yml` | VM shutdown; VM removal with its disk |
| `app/` | application code (Python), starter prompts, SELinux module |
| `collections/requirements.yml` | collections of the playbooks |

## Deploy

With the AutoDeploy use case deployer: pick the use case "Assistant team"
and the target AAP. Its nodes:

1. **infra**: runs `playbooks/aap-infra.yml` of this repository (catalog keys
   `infra_repository`, `infra_ref`, `infra_playbook`) with the private
   checkout, the AutoDeploy private checkout and the shared role `rhel_vm`:
   creates the VM if it is not defined (else leaves it), sets up a new VM,
   installs or converges the assistant team, restores the saved logins
   (best effort) and runs the functional test. The job log ends with a
   report of the logins per profile and the roster, then the test result.
2. **content**: the AAP objects of the private `aap-content/` (project,
   inventory "Assistant Team" with the hypervisor and the VM, the machine
   credential, the job templates below).

Rerunning converges the installation; a changed VM size or address needs
"Assistant Team - Retire VM" first. No job template deploys.

Job templates: "Assistant Team - Functional Test", "Assistant Team - Shutdown
VM" (keeps the disk), "Assistant Team - Retire VM" (removes VM and disk
`/opt/vms/assistant-team.qcow2`; the base image and the DHCP reservation stay).

## Demo flow

As the runtime account on the VM (`sudo -iu ac-agents`; `team` is
`~/ac-agents/bin/team`; guide on the VM:
`~/ac-agents/README.md`):

1. Logins: `~/ac-agents/bin/team setup --list` shows the saved ones; log in
   the missing profiles of the roster with `./login` in
   `~/ac-agents/model-environments/<profile>/`.
2. `team create-project demo`, write the goal under `[Project]` in
   `~/ac-agents/projects/demo/assistant-prompt.md`.
3. `team start demo`, `team attach demo orchestrator` (Ctrl-B D detaches),
   `team watch -f demo` for the discussion, `team status demo`.
4. Read the reports in `projects/demo/operator-reports/`, `team stop demo`.

## Functional test

`playbooks/functional-test.yml`, last step of every infra run and job template
"Assistant Team - Functional Test".

- Prerequisites: the deployed VM; inventory group `assistant_team` with host
  variable `assistant_team_user`; the machine credential.
- Command (by hand): `ansible-playbook -i <inventory> playbooks/functional-test.yml`.
- Expected: `team --help` lists the project commands; `team setup --list`
  shows all eight profiles installed; `validate_projects.py` creates two
  disposable projects with dummy harnesses, starts eight containers each,
  checks shared and private mounts, broker messages, the live stream, the
  summarizer report and stop/restart isolation, then removes them. No logins
  and no model calls; a saved login is not tested.

## Configuration (private repository)

- `aap-infra/assistant-team-infra.yml`: VM (name, MAC, address in the
  privately selected network range, sizes), runtime account, roster, Vertex
  region and models, Google Cloud CLI switch, paths into the AutoDeploy
  private checkout (network, automation account, SSH key, Red Hat key).
- `env_variables.yml` (inline vault, vault ID cac): `vaulted_assistant_team_logins`,
  `vaulted_assistant_team_vertex_project`.
- `aap-content/`: the AAP objects.

Code constants (CLI versions, download checksums, profile layout) are in
`playbooks/roles/assistant_team/vars/main.yml`: they must match the
application (`VERSIONS` in `app/routing/connector-team.py`).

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
    # replace the value in env_variables.yml, delete both plaintext copies

A saved login is not proof of model access (tokens expire).

## Gaps and raw steps

- No module copies files out of an image: `shell` with `podman run … tar | tar`
  (keeps ownership and SELinux labels of the home).
- No module enables lingering, grows a disk image or edits one offline:
  `loginctl` (with `creates`), and in `rhel_vm` `qemu-img`/`virt-customize`.
- Images are built with `redhat.rhel_system_roles.podman_image`, the module
  of the certified collection's podman role.
- The team's role names and a new project's default assignment are fixed in
  the application (`environment-config.py`); the private roster renders the
  role definitions and must name the same eight roles.

## History

[design_decisions_history.md](design_decisions_history.md); the rewrite of
2026-12-08 removed the old deployment stacks (the history keeps them).
