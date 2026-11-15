# assistant-team

This code repository is public. Environment configuration and authentication
snapshots stay encrypted in the private companion repository, `assistant-team-secrets`.

## Temporary Linux deployment logging

The owner requested `no_log: false` until a clean deployment is verified. The
existing basic Linux VM deployment and its called input, configuration-loader,
identity, bootstrap and release tasks now expose their diagnostic output. The
shared external configuration loader follows this policy wherever it is called.
Native credential-argument redaction and all authentication, TLS, identity,
ownership, isolation and cleanup checks are unchanged. Keep raw job logs private
and redact them before sharing; never commit them or decrypted settings.

This logging-only change does not adopt a new VM creator, run a deployment or
prove a failure-free installation. Independently pinned downstream task sources
must select the same accepted behavior with its logging-only backport.

Version 1.0.0 consolidates the approved deployment, environment layout, native team communication and private-reader features. See [release notes](RELEASE_NOTES.md#100) for scope and live-verification limits. Existing deployments are not automatically migrated.

Current communication development continues with agents-connector and tmux.
The [communication architecture review in TODO](TODO.md) compares this route,
acpx with a replacement coordinator, and their combination; no migration is agreed.

Fresh complete and portable deployments restore missing model credentials from
an encrypted snapshot in the private companion secrets repository. See
[authentication replication](docs/AUTH_REPLICATION.md) for account boundaries,
refreshing snapshots and the difference between saved credentials and usable access.

Deployment and recovery Vault files were removed from all published branch and
tag histories in version 1.4.5. Active configuration remains in the private
companion repository. Existing clones must be replaced or scrubbed before further
pushes; merging the old history would restore the removed files. Historical tags
preserve their code but no longer include environment configuration.

Fresh installs use PREFIX/ac-agents. Existing home-level installations require a separately approved migration; see [migration prerequisites](INSTALLATION_MIGRATION.md).

Permission management is a scoped design proposal, not implemented automation:
[generated policies and private approval notifications](docs/PERMISSION_MANAGEMENT.md).
Current roles retain native approvals; a running process alone does not prove readiness.
## Fresh project startup

Each project owns its shared workspace and eight isolated role homes/workspaces.
Starting it creates eight project-specific containers. Project creation prepares
native setup defaults, and launch reconciles missing defaults after account
selection: Claude's theme/onboarding state and trust for its generated `/workspace`,
and Gemini CLI's exact workspace trust and disabled in-container self-updates.
Before its first interactive launch, Codex queries its own native hook hashes,
checks the exact three generated broker commands/source/events against this
project's token, and persists only those hashes through its native config API.
Additional or modified hook definitions require operator review; no hash is copied
from another project and no hook-trust bypass flag is used.

Existing preferences and explicit distrust are preserved; malformed or linked
configuration is refused. Provider authentication is separate and is never marked
successful by onboarding preparation. No other project's home/history is copied.

Tool approvals, sandboxing and private-reader isolation remain in force. These
setup defaults apply only to project role homes; they do not migrate the original
home-level environment or silently accept new provider legal/data-use terms.

## Private passive reader design

Fresh installations include the new role arrangement. Existing environments retain
their previous arrangement until explicitly updated. The earlier
DECISIONS.log verification failed because its Ansible-created file had user_home_t
rather than the shared mount's container_file_t label; the file remains empty.
That orchestrator-requested workflow is superseded, and no label fix was deployed.

The participating team is orchestrator plus builder, investigator and challenger.
Summarizer and observer are independent private raw-discussion readers, not team
participants. Neither registers with the worker broker, accepts addressed messages,
answers questions, contacts the orchestrator or receives a shared-workspace mount.
Private/corporate connectors retain their separate existing scope.

A deterministic host listener subscribes to broker events and rebuilds allowlisted
raw worker communication from SQLite message rows. Event bursts and work arriving
while a reader is busy are coalesced; there is no timed model polling. Each reader
gets read-only /context inputs and writes only its own private draft. Private native
lifecycle callbacks report start/busy/done, granting no team messaging capability.
The host appends changed drafts to operator-only outputs and suppresses unchanged
content. No new paid fallback or task-specific model selection is introduced.

The operator can use:

```sh
tail -f ~/ac-agents/projects/NAME/operator-reports/SUMMARY.md
tail -f ~/ac-agents/projects/NAME/operator-reports/ASSESSMENT.log
```

The first is a dense high-level summary of accepted outcomes, significant open
questions and blockers; the second is an evidence-based capability/quality/design
assessment. Routine progress, raw tool chatter and private connector content are
excluded. The observer sends no feedback into team activity. Current private-reader
support requires Claude profiles; unsupported assignments fail explicitly without
silently changing vendor or account. Native tool permission gates remain in force; project setup defaults are described above. Source tests are not proof of deployed native lifecycle behavior.

Visibility isolation does not erase previous conversations or hide this framework
from an agent asked to inspect its source. Operator-owned project files, previous
role instructions and historical messages may disclose old role information; a
stopped migration and clean conversations need separate review. Do not represent
same-host-user isolation as a boundary against the trusted host administrator.


For another working session, start with [the reusable session rules](SESSION_RULES.md)
and `AGENTS.md`. The rules collect our collaboration, security, deployment, design,
and versioning decisions without including environment credentials.

Deployment and configuration use Ansible where it provides clear, reliable
behavior, preferring a suitable certified collection without adding unnecessary
architecture. Runtime command and messaging logic remains application code.

Version 0.7.0 applies practical Ansible good practices: documented and typed role
interfaces, role-owned variable names, explicit privilege changes, a reboot handler,
and idempotent role instructions. The complete AAP recovery installation succeeded;
the refactoring also passed the same configuration-only job (1380).
Production-profile Ansible lint and 71 local tests pass. See the
[good-practices review](ANSIBLE_GOOD_PRACTICES.md) for applied changes and gaps. Role READMEs describe
check-mode limits; this is not a claim of universal check-mode support.

The published 0.0.1 tag remains the earlier baseline. Google Cloud SDK 588.0.0
is installed in isolated work profiles. Personal Gemini uses the supported
Antigravity native CLI; installation is not model-access proof. Its native team adapter uses the same scoped broker and tmux wake path.

Private project for an assistant team. Application requirements are still being defined.

## Gemini MCP JSON-text compatibility

Gemini CLI 0.63 promotes JSON in a tool's first text block into `structuredContent`
without checking whether it is an object. The stock connector correctly returns
text-only JSON arrays for inbox/peer queries; Gemini then rejects its own promoted
array as an invalid record. A Gemini-only stdio adapter adds an object envelope for
successful JSON array/scalar text results, preserving the original text, request IDs,
errors and broker semantics. Claude and Codex continue using the unmodified stock
shim directly. Native harnesses and the stock broker executable are unchanged.

Ansible installs the adapter into the existing read-only connector binary mount and
generates Gemini's MCP command at initialization. Its focused Ansible tag includes
all path/account prerequisites and only copies the adapter/routing files. Existing MCP processes need an
explicit controlled reconnect or project restart to pick up configuration; this
source fix does not restart an active team or alter trust/tool approval settings.
No model-based acceptance is implied by the model-free transport tests. For an
existing project, the opt-in `agents_connector_repair_gemini_project` and
`agents_connector_repair_gemini_role` variables select a guarded configuration
repair: only the stock MCP command is wrapped, an owner-only backup is retained,
and all model/auth/hooks/other-server settings are preserved. Unknown commands,
unsafe links and non-Gemini roles are refused; native processes stay running.

## Security

Model authentication stays outside this application/code repository. By explicit
operator decision, the private companion assistant-team-secrets repository may
store Ansible Vault-encrypted model authentication and deployment configuration.
Vault passwords, plaintext login caches and decrypted output remain outside Git.

The companion contains `vaults/bootstrap-auth_vault.yml` with the selected
bootstrap profiles, separate from deployment definitions. Deployment decrypts it
through the attached Vault credential and restores only missing allowlisted files
for enabled profiles. Existing credentials, project-role refresh streams and
running projects are preserved. Restored credentials are saved/unverified: a
snapshot neither renews revoked credentials nor proves provider entitlement.
Refresh the snapshot after a successful operator login; see the source repository's
`docs/AUTH_REPLICATION.md` for the capture and AAP synchronization workflow.
The private metadata-only restore report is
`environment-logs/auth-restore/latest.json` below the installation root. To deploy
without model authentication intentionally, set
`native_auth_vault_restore_enabled: false`.

For an installation-only acceptance test, save that supported flag on the
complete-deployment Job Template. Native CLI versions and the disposable project
validator can then be checked without restoring saved provider credentials,
logging in or invoking a model. Authentication and provider entitlement remain
separate acceptance work.

Inventory API access preserves the execution environment's active default trust
and appends the declared lifecycle CA in a private job-local PEM file. This
supports an AAP hostname that resolves to its trusted internal endpoint inside the
runtime as well as externally issued certificates. URI calls and later inventory
registration share that combined file; certificate verification stays enabled,
malformed CA input fails closed, and global trust and token handling are unchanged.

Fresh inventory registration sends the group association as one typed JSON mapping,
so its host identifier remains an integer in both Ansible templating modes. A
registration failure remains a failed deployment; preserve the created VM and
repair its exact inventory association before a configuration-only retry.

For an interrupted fresh generic registration that created the host but failed its
group association, use the same complete-deployment template with only Job Tags
`repair_inventory_registration` and the original `deployment_vm_name`. Preview
with Check first. It requires the exact selected encrypted profile, pinned
hypervisor and native clone, plus one explicitly bound inventory host with zero
direct or inherited groups. Apply adds only the existing `assistant_team` group,
verifies the association and ends that invocation. It does not provision, update,
install software or change isolation. Existing grouped or production hosts are
refused. Then resume the same VM with `guest_config`; the normal ownership guard
is unchanged. The same restricted injected lifecycle bearer performs the repair.
Repair accepts one matched hypervisor host, whether selected by host alias or
group; the same exact SSH/machine/profile checks still apply.

Recovery SSH ports and interrupted-registration host/group IDs accept the
metadata-tagged integers produced by native Ansible loaders, including Core 2.20.
Booleans, numeric strings, floats and invalid ranges remain refused; the exact
target, inventory ownership, host keys and production guards still apply.

Check preview prepares its private EE-local TLS bundle and performs verified
read-only API/native checks; it still skips the group-association POST.
Explicit repair also ends each following normal play before role argument
validation or always-tagged tasks, including when a guest group already exists.
The pinned shared lifecycle accepts a canonical Controller SSH port string only
when it matches the exact integer pin. Connection settings and all other
identity, source-job, TLS and saved-policy checks stay unchanged.

Repository privacy does not replace encryption. Store all environment-specific
data, including usernames, hostnames, addresses, credentials, and tokens, in
Ansible Vault-encrypted files. Plaintext documentation and examples must use
generic placeholders. Never commit the Vault password file or decrypted output.

## Vault setup

All five active encrypted deployment/recovery inputs live in the private companion
checkout at `../assistant-team-secrets/vaults/configuration/`, outside this code
repository. Their names are `environment_vault.yml`, `fresh_test_vault.yml`,
`retire_test_vault.yml`, `claude_auth_recovery_vault.yml` and
`codex_auth_recovery_vault.yml`. Existing encrypted snapshots elsewhere in that
companion repository are preserved separately; they are not these active inputs.

Ansible and Git must already be available. Keep the Vault password file outside
Git and supply it using `--vault-password-file` or `ANSIBLE_VAULT_PASSWORD_FILE`.
AAP uses its attached Vault credential. This migration preserves ciphertext and
the existing encryption password; it does not rotate secrets or rewrite old Git
history, which still contains the previously committed encrypted files.

```bash
export ANSIBLE_VAULT_PASSWORD_FILE=/private/vpf
ansible-vault edit ../assistant-team-secrets/vaults/configuration/environment_vault.yml
ansible-vault encrypt /private/environment-specific_vault.yml
```

Playbooks resolve an explicit configuration-file override first, then the matching
`AC_AGENTS_*_VAULT_FILE` injected environment variable, then the companion checkout.
Set `assistant_secret_config_root` to another private configuration directory when
using a different checkout layout. Missing files fail clearly; there is no fallback
to former files in this code repository. Encrypted files use `NAME_vault.yml`.

### AAP configuration snapshots

AAP jobs receive six ciphertext files (five configuration inputs plus the bootstrap
authentication snapshot) through one custom credential, alongside
the existing Machine and Vault credentials. The custom credential injects file
paths, not decrypted values. No additional runtime GitHub token or repository
checkout is needed inside a deployment job.

After editing and committing companion configuration or authentication files, synchronize their
ciphertext snapshots into AAP:

```bash
export CONTROLLER_HOST=https://controller.example.invalid
export CONTROLLER_OAUTH_TOKEN  # supplied securely by the operator
export CONTROLLER_ORGANIZATION=ORG_ID
ansible-playbook src/sync_secret_configs.yml
```

Use `controller_secret_configs_checkout` when the secrets checkout is not the
standard sibling directory. An explicit `controller_secret_configs_job_templates`
list of template IDs also attaches the snapshot credential to those templates,
preserving their other credentials. Synchronization uses the existing authorized
controller token, never decrypts the Vault files, and tracks their source Git
revision and checksums for repeatable updates. The secrets repository remains the
authoritative source: repeat synchronization after configuration changes; AAP's
injected files are a deployment snapshot, not an automatically refreshed checkout.
The snapshot credential does not replace the Vault-password credential.

## Layout

- `../assistant-team-secrets/vaults/configuration/`: external encrypted deployment/recovery inputs.
- `src/roles/secret_config/`: common protected external-file resolver.
- `src/restore_native_auth_vault.yml`: restore missing authentication on an existing destination.
- `src/refresh_native_auth_vault.yml`: refresh the encrypted auth snapshot after source re-login; unchanged credentials produce no new commit or persistent changes.
- `src/configure_auth_vault_refresh.yml`: configure the dedicated protected AAP refresh job.
- `src/sync_secret_configs.yml`: synchronize ciphertext snapshots into AAP credentials.
- `src/deploy_linux_vm.yml`: calls the provisioning, guest verification, and update roles.
- `src/roles/linux_vm/`: image cloning, cleanup, identity reset, boot, and guest discovery.
- `src/roles/linux_guest/`: guest access, identity, resource, and cleanup verification.
- `src/roles/linux_updates/`: RHEL registration, full updates, reboot, and result publication.
- `AGENTS.md`: project access and reproducible-change requirements.
- `src/configure_assistant_containers.yml`: certified rootless Podman foundation and four native images.
- `src/inspect_container_host.yml`: optional read-only controller preflight.
- `collections/requirements.yml`: pinned certified collection dependency.
- `docs/architecture.md`: accepted application design awaiting implementation.
- `tests/test_deployment.py`: launch-validation tests without VM changes.
- `tests/test_clone_cleanup.py`: checks that cleanup preserves protected accounts.
- `tests/test_identity_reset.py`: identity reset with a missing legacy D-Bus directory.
- `ansible.cfg`: project Ansible defaults; Vault passwords are supplied externally.
- `design_decisions_history.md`: decisions and implementation commit references.

Add application source in `src/`, tests in `tests/`, and static assets in `assets/`
when implementation begins. No application build, runtime, test, or formatting
toolchain has been selected yet.

## Infrastructure

[Linux deployment follow-up](TODO.md#linux-vm-deployment-boundaries-and-shared-code) tracks clarification of the basic and complete Linux
playbooks and reuse of the umbrella generic RHEL VM deployment for basic VM
creation. This remains planned work; current deployment behavior is unchanged.

### Ordinary upstream-image clients

Normal client deployments use explicit `linux_vm_upstream` inputs
with the existing Generic Linux VM Deployment playbook. It is mutually exclusive
with `linux_vm_recovery` and preserves the existing encrypted guest login. The
mapping requires the selected VM/image/network/destination fields, independently
verified hypervisor SSH keys and machine ID, an exact source-image SHA-256 and
the expected libvirt network bridge. It hard-requires `generic_image: true` and
`update_packages: false`; cloud-init package updates and upgrades are explicitly
disabled. Fresh clone identity, strict SSH on both hops, standalone-image and
no-overwrite checks remain required.

This route leaves ordinary production networking unchanged. It does not call
recovery policy observation, firewall/CaC publication or recovery release. Existing
isolated-recovery inputs, preflight and release remain the default for that route.
Native provenance uses a distinct `generic-upstream` type so a normal client
cannot be silently treated as an isolated-recovery guest. Recovery retirement
and application inventory registration are not added for normal clients.

The normal route is implemented and validated by focused Core 2.20 fixtures.
Source tests do not establish live client deployment or application acceptance.
Keep populated image, network and pin settings in the existing encrypted project
configuration. No new credential source, service or job template is proposed.

`src/deploy_linux_vm.yml` adapts the existing golden-image Linux VM setup
playbook for the **Generic Linux VM Deployment** AAP job template. It provisions
one VM, waits for its DHCP lease by MAC address, and verifies authenticated
Ansible access, Linux, the hostname, CPUs, and available memory. It does not install AAP.
Memory verification checks the exact allocation in libvirt and accounts for the
guest kernel's crash-recovery reservation when checking usable RAM. Controller
artifacts report allocated RAM, guest-visible RAM, and the crash reservation separately.
The libvirt assertion uses a YAML string, including its colon-containing match,
so native Ansible evaluates the strict comparison. Resume an existing guest with
`guest_config` after an interrupted verification; preserve the same resource inputs.

Launch variables are `vm_name`, `vm_vcpus`, `vm_memory_mb`, and `vm_disk_gb`.
Defaults are 2 vCPUs, 4096 MiB RAM, and a 20 GiB disk. The VM name defaults to
the encrypted configuration. Environment settings and guest credentials are
under `provisioning` in the companion `configuration/environment_vault.yml`. AAP must supply the configuration snapshot, Vault
and hypervisor machine credentials. Its project can read this public code
repository over HTTPS without a GitHub source-control credential. Access to the
private companion repository still requires its own authorization.

The same playbook supports a standalone upstream RHEL image on an explicitly
pinned recovery hypervisor. Supply the nonsecret `linux_vm_recovery` image,
network and pin values. The existing encrypted environment snapshot remains the
sole guest SSH/bootstrap credential source; the playbook merges the explicit
recovery inputs after loading that file in both plays. The pin includes the managed address/account/port,
machine ID and verified public SSH keys. The inventory address and actual remote
identity must match before a disk write, and the existing persistent isolation
policy must pass without modification. Guest SSH crosses this hypervisor and
verifies fresh guest host keys, protecting deployments with overlapping private networks.

For this mode, the role creates the management account and host keys inside only
the new clone, with customization networking disabled. The password is read from
a protected temporary file, and temporary passwords/private host keys are removed
on success or failure. The original upstream image is never customized. Recovery
guests use q35, host-passthrough CPU, explicit core topology and virtio disk/network
devices. The disk must be at least the upstream image's virtual size.

Set `linux_vm_recovery.update_packages: false` for deliberately isolated minimal demo
guests. This skips RHSM registration and package updates; other deployments keep
the existing update behavior. Root-filesystem growth and authenticated guest
resource verification still run. The `generic_linux_vm` job artifact reports the
verified VM UUID, disk, MAC/IP, public host keys, image hash and hypervisor identity
for the caller's existing encrypted deployment record and exact decommissioning.
It contains no password or private key. Reuse the same playbook with different
saved resource inputs for different guests; the playbook does not allocate names
or install AAP/the assistant application.

The complete-deployment playbook also accepts a selected encrypted fresh-test
profile containing the existing generic-image inputs and hypervisor pin. Use a
separate guest for this test. Canonical names such as `example-v07` and existing
numeric names remain supported; live inventory ownership and production
retirement protection still apply. The existing encrypted-file credential can
inject a selected profile without replacing the original companion files. When
synchronizing it directly, provide the complete existing
`controller_secret_configs_files` mapping with the selected fresh and retirement
files; the default mapping continues to use the original profiles.

Package downloads require separately reviewed bootstrap network access. Complete
deployment requests the approved public IPv4 TCP 443 permission after
authenticated base and root-capacity verification; private/reserved and production
destinations stay blocked. A selected encrypted generic-guest profile may explicitly
set `container_build_http_bootstrap: true` to request public IPv4 TCP 80 after
that HTTPS ownership publication and before software installation. The flag
defaults to false and applies only to that profile's exact VM name and reviewed
hypervisor pin; a different launch name cannot inherit it. HTTP grants no access
to host services or other guests. It never enables full guest access merely to install
software. Only after
authenticated guest checks, root growth, updates, all software roles and model-free
installation validation succeed does it invoke the same pinned release tasks as
generic Linux deployment. The existing quarantine's production destination block
and normal host firewall remain. Package-update provenance is true only after the
update role's final check has completed. Generic Linux deployment keeps its
existing verification/update/release order.

The completed configuration-only acceptance at public `4b7c096` (1.11.2)
passed DNF verification, all four CLI image/version checks, model-free project
validation and the normal final isolation release. Its generic guest artifact
incorrectly kept `packages_updated: false` while `linux_vm_dnf_updated` was true:
the caller read a name missing the producer register's two leading underscores.
Future provenance now reads the actual completed check; skipped checks stay
false and pending updates fail before publication. Historical artifacts and the
existing saved false value are not rewritten. This metadata correction does not
rerun the successful installation or claim provider authentication/model access.

A failed software installation remains a failed job. Retry the complete template
with its existing Job Tags prompt set to `guest_config` and the same explicit
deployment name; it resolves the registered guest rather than creating a second
VM. If an earlier permission changed the isolation policy, refresh only the
selected encrypted profile and its stored ciphertext from the canonical policy
before retrying. The exact native policy preflight remains enforced; automatic
cross-inventory policy refresh is not implemented. Do not rerun provisioning over
an existing disk.

The normal retirement template also handles this pinned generic guest. Its
read-only plan resolves saved ownership from existing encrypted CaC and source
inventory before deletion. Execute only after the installation test succeeds.
Run this template from the existing hypervisor-only execution inventory, separate
from the managed Assistant inventory named by its lifecycle API credential.
Controller blocks host deletion while any job uses that host's inventory,
including the retirement job itself; an execution limit does not avoid the block.
An early AAP prerequisite check refuses that configuration before physical changes.
The private capture selects the compatible existing inventory and keeps the same
API target and scoped credential; no additional inventory, job or grant is created.
It gracefully stops the exact VM, rechecks its UUID and exclusive clone, removes
that domain and disk, then removes its static DHCP reservation and own
bootstrap/full-release policy entries. Shared publication completes before its
Assistant inventory row is deleted. A failed publication can retry using saved
ownership without connecting to the deleted guest. Once both records are gone,
a repeat requires the domain and both canonical disk paths to be absent and
makes no further permission change. Dynamic DHCP lease cache is reported
separately; unrelated guests, source images and normal firewall rules remain.
Unsupported guest-to-host grants refuse planning before deletion. Legacy test
profiles retain their stricter existing retirement behavior.
When the VM and its shared ownership record are already gone, the shared plan
retains a real null guest value in both Ansible templating modes. A normal retry
can finish the remaining application inventory deletion without inventing an
identity or repeating physical deletion; native domain/disk absence is still required.

The private companion includes **Deploy AIOps Linux Demo VM** as the eighth
ordinary Assistant template. Its existing optional-section mapping is referenced
once through a native YAML alias, preserving the other seven definitions. It
uses the receiving AAP's existing recovery inventory and seven credentials;
normal CaC import installs the definition without launching a guest.
Its saved empty `linux_vm_recovery` and `vm_name` reject missing launch inputs
before legacy snapshot routing can be used. Guest credential overrides are
rejected; the existing encrypted file is authoritative. Keep the Job Template limit empty so its
second play can verify the newly added guest.

After authenticated guest verification and configuration succeed, recovery-mode
deployments call `linux_recovery_release` in the same job. The role checks out a
pinned public AutoDeploy revision and includes its shared release role. That role
preflights the running source job and saved policy, verifies actual VM ownership,
then releases only that guest from extra recovery isolation. Declared production
destinations remain blocked; normal firewalld, other guests, private MCP policy
and IPv6 quarantine remain in place. The existing source API, Git writer, CaC
Vault and source CA credentials must be attached to this same template so the
transition is saved in encrypted CaC and source inventory. Failed guest setup
does not release isolation, and incomplete policy publication fails the job.
For an existing generic guest, rerun with `guest_config` tags to verify and release
it without cloning or replacing its disk. Check mode validates without releasing.
The retained VM verifier requires bootstrap provenance in persistent libvirt XML and
independently checks the running guest's devices. A description saved with
`virsh desc --config` after startup need not appear in running XML; any live copy
must still match. Failed helper output is checked before JSON parsing or rollback.

The current dependency pin selects AutoDeploy implementation `a0350761` (0.62.7),
a minimal backport of the reviewed runtime with bounded Source policy-alias
reconciliation. Before the existing release guard validates the current guest,
it proves and fills only missing canonical Windows NIC releases from the current
generation on the exact hypervisor. Foreign or unknown owners, reordered existing
identities and other policy changes still refuse. Planning remains read-only;
existing native checks and application precede publication. Opt-in repaired PATCHes
check the complete preimage and exact readback without claiming atomic CAS.
This caller pin update requires normal AAP synchronization and separate live
acceptance; publishing this branch does not activate it on a controller.
Its native YAML serializer supports Core 2.20's dumper factory. The previous
dependency could abort after guest verification, before publication; resume that
existing guest with `guest_config` after synchronizing this caller. Local
compatibility checks do not establish successful native guest publication.
It reads each instance's Zabbix firewall settings from its
`zabbix.configuration.firewall` section. Publish and synchronize this caller with
the matching encrypted CaC layout before running lifecycle jobs; old callers and
stale explicit dependency overrides must not run against that layout.
The existing eleven-case recovery suite passed under cached Core 2.20.10,
including fixed-pin refusal, protected input loading and strict SSH checks.
A separate native YAML check reproduced the old dependency failure and verified
the fixed serializer's value and literal-tag preservation. Scoped production
role lint and deployment/retirement syntax passed. These checks do not establish
live guest publication; the normal configuration continuation remains required.
Recovery preflight and lifecycle policy changes use the native
Ansible firewall path; no installed host helper or host JSON is used. An explicit
saved override must match the maintained dependency pin. Linux guest publication retains the verified guest's
`ansible_user` and `ansible_port` alongside the same values in `vm_resource`,
so AIOps can consume the newly published host without manual inventory edits.
It changes no account, key, port or credential interface. It retains bounded
public HTTP/HTTPS bootstrap for an already owned verified generic guest, exact
generic-guest retirement including those permissions, and renamed AAP inventory
entries through their existing verified physical VM identity. A fresh source AAP can save guest release without
having the optional Hactar inventory installed: absence is accepted only after
an authenticated source API superuser check. Required shared and recovery
inventories, guest ownership, production exclusions and trusted HTTPS remain
mandatory. This dependency update does not create another job or change the
existing credential interface.

A selected-successor full software test and normal retirement passed at pinned
`73a74ac` (1.11.8): real package verification, CLI checks, disposable project
isolation and complete owned-guest cleanup, preserving the other guests and
source image. The generic package-update flag was true. No provider credentials
were restored and no model inference ran. The native-firewall consumer has focused
caller checks; its next normal minimal-guest consumption remains separate.
The reviewed shared code also saves exact native
firewalld rule declarations with approved management/installation policy changes,
so a later host firewall run can preserve those grants. It treats absent group
variables as a mapping at the collection boundary without changing explicit
values or literal templates.

The publisher reads encrypted repository settings from the current native action
plugin path on each invocation. Repeated HTTPS, HTTP, final-release or retirement
steps therefore work after an earlier temporary checkout has been cleaned up.
A missing or invalid current plugin path refuses publication; it never falls
back to a deleted checkout or changes authentication, identity or policy checks.
Each invocation retains its existing temporary-checkout cleanup.

Normal source job 3282 passed this configuration-only path on one existing test
guest using revision `6098490` and pinned AutoDeploy implementation `d2d7254`.
Independent inspection confirmed the exact selected release, unchanged VM
definitions and ordinary host services, working public connectivity and blocked
production access. The encrypted policy and source inventory match the intended
transition, preserving instance tokens, allocation history and existing literal
template tags. No provisioning or package updates ran. Other guests remain
restricted; this does not prove every guest type or the complete recovery cycle.

For each recovery launch, provide concrete values for these keys:

| Launch key | Required value |
|---|---|
| `vm_name`, `linux_vm_recovery.vm_name` | The same already allocated guest name. |
| `vm_vcpus`, `vm_memory_mb`, `vm_disk_gb` | Requested CPU cores, RAM in MiB and disk in GiB. |
| `linux_vm_recovery.golden_image_path`, `vm_dir`, `vm_domain`, `vm_network` | The saved upstream image and destination values; all four are nested under `linux_vm_recovery`. |
| `linux_vm_recovery.generic_image`, `linux_vm_recovery.update_packages` | `true` and `false`, respectively, for these isolated minimal guests. |
| `linux_vm_recovery.hypervisor_pin` | The independently verified address, managed account/port, machine ID and public SSH keys. |
| `linux_vm_recovery.isolation_policy` | The complete current approved base isolation CaC mapping. |

The resulting disk path is `linux_vm_recovery.vm_dir/<vm_name>.disk.qcow2`. The
existing `provisioning.guest_ssh_user`, `guest_ssh_password` and
`guest_become_password` are read from the encrypted environment file, not from
Controller launch variables. Ordinary generic deployments keep their existing
configuration interface.

Live acceptance verified two separate upstream-image guests through this source
template: one with 1 CPU, 2 GiB RAM and a 10 GiB disk, and another with 4 CPU
cores, 4 GiB RAM and a 20 GiB disk. Both passed authenticated SSH/sudo, hostname,
resource and root-filesystem checks. Independent hypervisor readback confirmed
their running state, exact disk ownership and distinct machine IDs and SSH keys.
Those original guest acceptance runs left isolation and the source image unchanged.
Current recovery deployments additionally publish the verified per-guest release
in the existing encrypted inventory and policy; guest application data does not
belong in the AAP allocation record.
These minimal guests do not include a container runtime; MCP and application
services require their separately configured prerequisites.

Provisioning refuses an existing VM or disk and refuses shrinking the golden
image. A failed deployment preserves resources for investigation; it does not
automatically delete or overwrite them. Increase `vm_disk_gb` if the golden
image is larger than the requested disk. Disk resizing changes the virtual disk
capacity; the guest root-growth role then expands the root partition and
filesystem.

For the existing AAP-derived golden-image mode, provisioning removes AAP installer
artifacts under `/opt/sources`,
the unused AAP service account and its home, associated lingering and sudo entry,
package caches, inherited shell histories, and logs from the cloned disk. The
automation access account is preserved. Configure `provisioning.aap_service_user`
in Vault; cleanup refuses to remove root, the automation account, or an account
with an unexpected home directory. The shared source image is never customized.
Guest verification checks that installer artifacts and the AAP account are absent.

With the default update policy, the job registers RHEL with the existing activation key if needed,
enables BaseOS and AppStream, updates every installed package with DNF, and
reboots if packages changed. It reconnects and requires `dnf --refresh check-update`
to return no pending updates before publishing success. Subscription details are
encrypted under `provisioning.rhsm_org` and `provisioning.rhsm_activation_key`.

If provisioning succeeded but guest configuration failed, rerun the same template
with the `guest_config` job tag and the same VM name. This discovers the existing
guest through libvirt and resumes guest configuration without cloning or replacing
its disk. The template must allow job tags at launch and must not use a hypervisor-only
host limit, because the later play runs against a dynamically added guest.

If offline customization failed before a VM was defined, use the `offline_recovery`
job tag to resume customization and boot from the existing disk without repeating
the copy or cleanup. Recovery refuses to customize a disk associated with a defined
VM. The owner's current temporary logging policy already exposes identity and
guest-resource verification diagnostics without either former diagnostic flag.
Raw logs can contain environment and credential values: keep them private and
redact them before sharing. Native module credential-argument redaction remains
in force.

The golden image supplies the guest access configuration. Provisioning resets
the cloned machine identity and host keys. Deployment logs currently follow the
temporary visible-logging policy; verified VM details are stored in AAP job
artifacts. Keep controller access
restricted, and record deployment details in the encrypted configuration file.

## Deployment status

Before publication, the repository synchronized successfully to its AAP project using a
repository-scoped GitHub credential. The Generic Linux VM Deployment template
has deployed and verified the first guest with 2 vCPUs, 4 GiB allocated RAM,
and a 40 GiB virtual disk. Installer cleanup, authenticated access, RHEL
registration, the full DNF update, reboot, and the final no-pending-updates check
all succeeded. Local syntax checks and all eight tests pass.

The earlier controller outage was attributed by the user to hypervisor memory
starvation; access recovered without replacing the AAP token. Controller
references, the approved hostname, address, and verified guest details remain in
the encrypted configuration. Application design has not started yet.

## Validation

Check that encrypted configuration decrypts without displaying its contents:

```bash
ansible-vault view ../assistant-team-secrets/vaults/configuration/environment_vault.yml >/dev/null
git diff --check
ansible-playbook --syntax-check -i 'localhost,' src/deploy_linux_vm.yml
python3 -m unittest discover -s tests -v
```

The tests reject unsafe names, invalid sizing, and multiple hypervisor targets
before remote work, and verify cleanup account guards without deleting files.
Python's standard library runs the suite; Ansible must already
be installed. Use `ansible-lint src/deploy_linux_vm.yml` when a working installation
is available. Local validation does not install additional dependencies.

## Project change workflow

Direct SSH with sudo is authorized for work on the project VM. Every lasting
configuration or design change must also be represented in separate Ansible
roles called by the project playbook, so a fresh deployment reproduces the
result. Update the README and decision history for the final design, commit and
push the automation and README together, and record the implementation commit
reference in the decision history. Interim experiments and retries do not need
individual decision entries. All environment-specific data remains encrypted.

The main conversation focuses on building and design. Background
subagents handle settled decisions in parallel when their tasks do not overlap or
endanger one another: configuration changes, Ansible
roles, documentation, validation, commits, and pushes. Independent design discussion
can continue while that work runs. A design agreement remains implementation
pending until the subagent reports it implemented and verified; dependent work
waits for that result. Completion notices are brief, and blockers requiring a
decision or approval return to the main conversation. The same security,
monitoring, and approval requirements apply to background work.

## Native assistant container foundation

`src/configure_assistant_containers.yml` calls separate `podman_host` and
`agent_images` roles for the deployed guest. The foundation prepares reusable
rootless Podman images for Claude Code, Codex CLI, Mistral Vibe, and Gemini CLI.
Certified `redhat.rhel_system_roles` 1.120.5 supplies the Podman host role and
`redhat.rhel_system_roles.podman_image` image builds. Obtain this collection from
the existing certified Automation Hub distribution; no community substitution
is configured. `collections/requirements.yml` pins the certified version.
CLI versions and base image digests are pinned in the image role defaults;
upgrades require an explicit version change and rebuild. For a Containerfile or
base change that keeps the same CLI version, set `assistant_rebuild_images: true`
for that deployment. The role preserves existing images on ordinary reruns and
checks free space before new builds. Rootless user lingering keeps the user
manager available for engine cgroups. A service override scoped to that account
delegates CPU, memory, and process controllers so container limits are enforced;
no model agents run as background services. Each image contains the
provider's native harness, rather than a custom replacement for its agent loop.

Current container builds retain their pinned Debian bases and HTTP package
downloads. The deferred rebuild targets UBI 10 in Beads `bead-wd-b3j`
([reference](TODO.md#beads-task-references)), with `ubi10/nodejs-22-minimal` and
`ubi10/nodejs-22` as candidates. Verify the actual RHEL 9 guest's x86-64-v3 CPU,
architecture and workload compatibility; use UBI 9 only as a fallback for
demonstrated compatibility problems. The [Red Hat policy](https://access.redhat.com/support/policy/rhel-container-compatibility)
describes workload-specific support, not blanket compatibility. The rebuild
remains deferred and does not change current deployment prerequisites.
Python/Vibe needs its own base choice.

Failed CLI image builds remain failed deployments. Diagnostics are saved only
below the existing private `environment-logs/image-build` directory with unique
filenames, directory mode `0700` and file mode `0600`. Files contain only the
build message, stdout, stderr and return code; invocation, environment and
credential fields are excluded. Build output remains hidden from Controller logs.

A dedicated password-locked runtime account, configured in Vault as
`containers.runtime_user`, has no sudo access. Each instance has a separate
workspace and persistent home directory, which includes its native authentication
and session state. Container processes run unprivileged with dropped capabilities,
no new privileges, a read-only image filesystem, resource limits, and only the
instance's two directories mounted. No host engine socket, general home directory,
SSH directory, or sudo access is exposed to agents. The engine's default seccomp
policy and SELinux private mount labels remain enabled. Outbound network access
is available for provider authentication and model calls; this is not a network
allowlist. No inbound ports or host loopback access are configured.

The launcher accepts role instructions and a participant roster supplied by the
operator. The operator roster is a JSON list of objects containing `role`,
`responsibility`, and boolean `worker_visible`. Every working role sees all
collaboration roles whose visibility is true. Observer/evaluator entries must
have visibility false: their identities and responsibilities are omitted from
worker instructions, and the source roster is not mounted into containers.
The roster grants no shared data, credentials, or communication capability.
Keep real role assignments and sensitive instructions in encrypted repository
inputs or protected operator files. No role roster is hardcoded.

Observer/evaluator access and reports will be separate from worker-readable
communications. Working agents receive no evaluation instructions or evaluation
reports. Company/private context and access boundaries remain in force. This
foundation implements instruction visibility only; a central discussion service,
observer runtime, report storage, and automated reassignment are not implemented.

Run these commands as the configured runtime account; use generic names locally:

```bash
assistant-instance init example-one codex --role-file /path/to/role.md --participants-file /path/to/participants.json
assistant-instance run example-one version
assistant-instance run example-one help
assistant-instance run example-one login
assistant-instance run example-one interactive
assistant-instance run example-one prompt 'Summarize the material in this workspace.'
```

Each instance uses a deterministic container name, preventing two concurrent
processes from sharing that instance's writable state. Different instances can
run concurrently. Defaults allow read-only assistant work: Codex uses its native
read-only sandbox, Claude print mode exposes reading/search tools only, Vibe
explicitly selects a custom read-tool agent in both interactive and programmatic
mode, and Gemini uses a read-tool allowlist. Interactive Claude retains its native
approval prompts. Permission bypass flags and arbitrary container flags are not
accepted by the launcher. Role text does not replace permission enforcement.

### Reproduce the foundation

Use Ansible 2.15 or later with the pinned certified collection installed through
an authenticated certified Automation Hub source. The collection has no additional
collection dependencies. Keep Hub endpoints and tokens in protected local
configuration or controller credentials. Configure the SSH connection to preserve
existing crypto policy and verify the guest host key; do not disable host checking.

```bash
ansible-galaxy collection install -r collections/requirements.yml
ansible-playbook --syntax-check -i 'localhost,' src/configure_assistant_containers.yml
ansible-playbook -i 'localhost,' src/configure_assistant_containers.yml
```

The first command assumes the approved certified Hub source is already configured;
its default community source is not a substitute. Set `ANSIBLE_COLLECTIONS_PATH`
when using a task-specific installed collection directory. The playbook loads
connection and runtime account details from Vault and creates its guest inventory
in memory. Local SSH control sockets use `/tmp`, keeping agent-managed home
configuration untouched.

The foundation verifies the native version, offline help, process UID, image
filesystem protections, absence of sudo, and persistence/isolation across two
instances per flavour. Validation containers use no network and no credentials;
temporary validation data is removed after the checks.

### Native role and authentication mechanisms

| Harness | Role instructions | Authentication prepared for operator |
| --- | --- | --- |
| Claude Code | Workspace `CLAUDE.md` | Native `claude auth login`; state in isolated home |
| Codex CLI | Workspace `AGENTS.md` | Native `codex login --device-auth`; isolated `.codex` |
| Mistral Vibe | Custom `.vibe/agents/instance.toml` and prompt | Native startup authentication flow; isolated `.vibe` |
| Gemini CLI | Workspace `GEMINI.md` | Native startup sign-in flow; isolated `.gemini` |

Provider access must be supplied separately for every intended instance. Images
contain no credentials and do not inherit this development session's credentials.
Login commands are operator actions; deployment and smoke tests do not sign in,
accept terms, or make model requests. For Vibe and Gemini, `login` starts the native
CLI authentication flow; exit after completing authentication. Headless methods
and subscription eligibility depend on the provider and account. Supply API
credentials through protected native instance configuration when applicable, never
in image build arguments, plaintext Git files, or command-line literals.

Official references: [Claude CLI](https://code.claude.com/docs/en/cli-reference),
[Codex CLI](https://learn.chatgpt.com/docs/codex/cli),
[Codex instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md),
[Vibe agents](https://docs.mistral.ai/vibe/code/cli/agents),
[Vibe installation](https://docs.mistral.ai/vibe/code/cli/install-setup),
[Gemini context](https://geminicli.com/docs/cli/gemini-md/), and
[Gemini authentication](https://geminicli.com/docs/get-started/authentication/).

### Foundation implementation status

All four images are built on the guest: Claude Code 2.1.292, Codex CLI 0.160.1,
Gemini CLI 0.63.0, and Mistral Vibe 2.26.0. Native offline version/help checks and
isolated-instance persistence checks passed. Kernel-enforced CPU, memory, and
process limits, zero effective capabilities, no-new-privileges, and read-only root
mounts also passed live checks. All fifteen local tests pass. Rootless engine verification passed;
ordinary reruns reuse the existing images. Filesystem capacity was sufficient,
so no partition or filesystem expansion was needed. Host trust was established
with the user's explicit approval for this fresh demo guest and subsequent SSH
connections require that recorded key.

Provider access still requires valid saved authentication or operator login; deployment
can restore saved bootstrap credentials, without starting model sessions. No
credentials were inherited and no model inference, paid API call, integration,
or external messaging was performed. The existing VM deployment remains verified.
No orchestrator, discussion service, observer, or persistent agent listener is
configured by this foundation.

`src/inspect_container_host.yml` calls a read-only preflight role through AAP.
It publishes the guest's SSH public key, root filesystem capacity, storage layout,
and installed container/system-role packages in protected controller artifacts.
Use this trusted controller result to establish agent-side SSH trust, and check
capacity before builds. The preflight does not update or install packages.

## Next design agreements

[Architecture agreements](docs/architecture.md) record the accepted SQLite
persistence direction, separate summarizer/orchestrator responsibilities, and one
observer producing distinct output and design evaluations. Observer access and
reports remain outside worker-readable communications. These application
components are agreed design work awaiting implementation; the container
foundation does not deploy them. Subscription exhaustion must pause work without
automatically switching to paid API usage.

### Persistent, attachable native sessions

`PROJECT` always means the project name. Each project has one team; its roles are
participants in that team, not separate projects. `ROLE` selects a participant
(such as `orchestrator` or `builder`); `ARCHIVE` selects a retained archive directory.

The selected Agents Connector setup below implements continuously running rootless
Podman containers with inside-container tmux for the four visible Claude/Codex/Gemini
profiles. Native authenticated sessions require usable saved credentials and explicit
launch; operator login is needed when credentials are absent or unusable. The
original foundation launcher remains available for short-lived isolated commands;
Vibe is not included in the selected connector setup.
Container launch waits up to 15 seconds for the idle tmux session before starting
a native harness. A stopped container or readiness timeout fails clearly without
a model request; existing idle sessions can be restored safely.
The connector image also includes process inspection (`procps`) required by Codex
app-server startup. A focused certified image rebuild and guarded failed-builder
repair can replace a dead Codex container without stopping other project agents.
Successful repair restores event wake-up bookkeeping; a marker-only recovery mode
can restore it for a verified live Codex session without restarting that session;
see the [connector role interface](src/roles/agents_connector/README.md).

Existing communication software is preferred over a new message service. Timed
inbox polling is rejected. The selected integration uses stock event-driven wake
and fixed tmux notices, with content delivered through authenticated MCP/hooks.
Generic native inbound transport across all harnesses remains unverified.

## Current assistant team setup

`src/configure_agents_connector.yml` calls separate host, connector, native
installation, account migration, Vertex authentication and project framework
roles. Run the container foundation first,
then this playbook; it reuses the existing pinned native images. Guest/account
details stay in Vault. The complete operator guide is installed as `~/ac-agents/README.md`
in the dedicated account's home, from
[its template](src/roles/agents_connector/templates/README.md.j2). A condensed
`~/ac-agents/README.TLDR.md` provides the minimum operator commands. Keep both guides
current when behavior changes.

```bash
ansible-playbook --syntax-check -i 'localhost,' src/configure_agents_connector.yml
ansible-playbook -i 'localhost,' src/configure_agents_connector.yml
```

Use the same certified collection and protected SSH configuration as the foundation.
`--tags native_auth,auth_sources` updates native login installations, prompt sources
and home-local controls without restarting the service group.

### Native installations and account login

The dedicated home contains eight isolated account profiles: `claude-work`,
`claude-priv`, `gemini-work`, `gemini-priv`, `codex-work`, `codex-priv`,
`mistral-work` and `mistral-priv`. Each provides `./login` and its
native `./claude`, `./gemini`, `./codex` or `./vibe`. Program artifacts are reused
from the pinned images; duplicated Claude code and Node runtime use hard links.
Vibe uses checksum-pinned Astral Python Build Standalone 3.12.15 to support the
guest's libc. No global CLI, npm, pip, gcloud or libc shim is installed.

```bash
cd ~/ac-agents/model-environments/claude-priv && ./login
cd ~/ac-agents/model-environments/gemini-priv && ./login
cd ~/ac-agents/model-environments/codex-priv && ./login
cd ~/ac-agents/model-environments/mistral-priv && ./login
```

Private Claude uses native OAuth login. Private Gemini selects personal Google
sign-in and removes competing API-key and Vertex environment settings from its
process. Work Claude and work Gemini use Vertex, with guided project, region and
model configuration and profile-local Application Default Credentials. Their
Cloud SDK installation is separately gated; those login flows cannot run until
the required SDK is installed. Codex uses device login and a file credential
store. Mistral opens Vibe's native setup wizard. Work and private labels for
Codex and Mistral select separate accounts; they do not imply Vertex support.
All eight wrappers
scope HOME, provider configuration, credentials, caches, state and temporary files
to their respective directory. Initial provider login is performed by the operator;
deployment can restore the selected encrypted bootstrap snapshot without repeating
that login. Installation does not accept provider terms or request model output. Choose the intended account;
there is
no automatic paid API fallback. Each login reports failure/cancellation or saved
credentials with model access unverified. Local credentials and a successful
login command do not prove model entitlement; verified access requires a separate
explicit model check. Such checks are not run automatically.

`./login --clear` removes that profile's saved authentication and matching
project-role copies, preserving program files, provider configuration and other
profiles. It refuses to clear an active native session or a running project
using that profile; stop those sessions first. Clearing local files does not
promise provider-wide remote revocation.

On explicit role launch, only missing credential files are seeded into that role's
isolated home. Claude copies only optional OAuth account metadata, not global MCP
or other settings. Existing role credentials retain their own native refresh state.
Work/private account sources are separate. Native hooks, prompts, workspaces and
sessions remain per role. Actual provider login/refresh behavior awaits operator
authentication; initial seeding does not promise automatic cross-role refresh sync.

Official references: [Gemini authentication](https://geminicli.com/docs/get-started/authentication/),
[Codex authentication](https://learn.chatgpt.com/docs/auth),
[Vibe setup](https://docs.mistral.ai/vibe/code/cli/install-setup), and
[portable Python](https://github.com/astral-sh/python-build-standalone/blob/main/docs/running.rst).

### Project-only roles and lifecycle

The redundant original non-project target, three services and eight container
objects are retired. Saved profile homes, authentication state, prompt defaults
and the original SQLite database remain; no actual project state is removed.
Ansible reruns do not recreate or start the original group. Commands without a
project name return a helpful error rather than starting shared default containers.

All eight role containers and native sessions belong to the selected project.
Only four collaboration roles join its worker broker; the observer and private/
corporate connectors remain separately scoped. Observer snapshots/private report
delivery remain manual, and external connector tools remain unconfigured.
The runtime home README starts with a short create/edit/start/attach workflow.
There is no all-projects master target.

### Project framework

New prompt templates use `[Project]` and `[Role: Investigator]` (likewise all eight
roles, including `[Role: Private Connector]`). Lines beginning with `#`, including
example instructions, are comments and are removed before delivery to harnesses.
Write active instructions below them or remove the `# Example:` prefix. Blank role
sections are allowed; examples are never silently activated. Existing `# Role:`
project files remain supported and are not overwritten. The new template/parser
is committed for future deployment; its deployment to the original VM is currently
held at the operator's request.

The separate `project_framework` Ansible role installs project-scoped control and
systemd instance units without restarting existing sessions. As the runtime user:

```bash
~/ac-agents/bin/team setup
~/ac-agents/bin/team setup --list
~/ac-agents/bin/team --help                    # all commands and required parameters
~/ac-agents/bin/team --list                    # project names + runtime status, without auth or DB reads
~/ac-agents/bin/team create-project my-project
${EDITOR:-vi} ~/ac-agents/projects/my-project/project.my-project.config
${EDITOR:-vi} ~/ac-agents/projects/my-project/assistant-prompt.md
# Fill [Project] and [Role: Name] with active instructions; # lines are inactive examples.
~/ac-agents/bin/team start my-project
~/ac-agents/bin/team status my-project
~/ac-agents/bin/team attach my-project orchestrator
~/ac-agents/bin/team watch my-project
~/ac-agents/bin/team stop my-project
~/ac-agents/bin/team restart my-project
```

Current command parameters (invoke `team` through the installation's `bin/team`):

| Command | Meaning |
| --- | --- |
| `create-project PROJECT` | Create one project, its team configuration and database. |
| `--list` / `list-projects` | List projects; no project parameter. |
| `start PROJECT` / `stop PROJECT` / `restart PROJECT` | Control that project's whole team. |
| `status PROJECT` / `watch PROJECT` | Inspect runtime state or follow its messages. |
| `attach PROJECT ROLE` | Attach one role's native session; detach with Ctrl-B D. |
| `archive PROJECT` / `destroy PROJECT` | Retain the stopped project as an archive or delete it. |
| `unarchive ARCHIVE` | Copy a retained archive into its dated project name, leaving it stopped. |
| `rename-project PROJECT NEW_PROJECT` | Rename a project and its identity; leave it stopped. |
| `apply-prompts PROJECT` | Render role instructions for the next native launch. |
| `preflight PROJECT` | Check assignments and saved-auth prerequisites. |
| `launch PROJECT ROLE` / `launch-all PROJECT` | Launch one or all native role sessions after checks. |
| `stop-containers PROJECT` | Stop only that project's role containers. |
| `refresh-observer PROJECT` | Refresh private reader context; observer feedback delivery is disabled. |

Use `--help` for every command, including environment setup and diagnostics.
The shorter verb-only command scheme is a proposal in TODO, not current behavior.

There is one environment per Linux user. `~/ac-agents/conf/environment.conf` records which
of the eight profiles are enabled; setup selects those profiles before offering
native logins. Listing distinguishes enabled, installed and locally saved
credentials, without making model requests. Disabling a profile preserves its
credentials and existing projects, but prevents new starts that require it.

Project listing status describes the target and named components: `running`,
`starting`, `stopping`, `stopped`, `failed`, `partial` or `unknown`. `partial` means
components are active while the target is inactive; `unknown` means a systemd or
Podman query failed and includes a bus/access suggestion. `running` describes the
target, not individual pane health or verified model access. Listing starts no
service and reads no project database, prompt or authentication contents.

Project completion commands are `~/ac-agents/bin/team archive PROJECT` and `~/ac-agents/bin/team destroy PROJECT`.
Both first check the named target, broker, gateway and containers, stop them only
if running, and verify that no project writer remains. Stopped containers are
removed without deleting images or shared model account profiles. A failed stop
leaves project data and configuration in place; an inactive project needs no
native harness or login to complete either operation.

Archive moves the whole project—including SQLite history/WAL/SHM, artifacts,
prompts and role state—to `~/ac-agents/project-archive/PROJECT-ddmmyyhhmm`, with its project-local
`project.PROJECT.config` inside. Every archive uses the operation-start local time
(day, month, two-digit year, 24-hour hour/minute), saved in private timestamp metadata.
Same-minute destination collisions fail before stopping; no archive is overwritten.
An archive matching the current project name exactly also blocks shutdown: use
`~/ac-agents/bin/team rename-project OLD NEW` before retrying (provided by the rename feature). Archive directories are private (0700), the assignment config is 0600,
and internal file modes and symlinks are preserved. Archives can include private
role-local authentication copies and must stay outside Git. Restore is not provided.
Destroy permanently deletes the project directory and its home-level config.
Enabled named service instances are disabled. Only their failed state is reset;
bounded nonloading unit-list checks verify that systemd forgets all four instances
before files are moved/deleted. If a reference prevents collection, files remain.
Shared systemd templates and other instances remain.
Do not start, restart or edit the same project concurrently with either operation.

`~/ac-agents/projects/PROJECT/project.PROJECT.config` is the sole authority for role-to-profile assignments.
Both configuration files use JSON and contain no authentication secrets. Project
assignments must select enabled profiles. Connector roles whose required account
is unavailable need an explicit assignment before startup; they do not silently
switch private and corporate contexts. The two private readers and two restricted connector roles require Claude.
The four visible collaboration roles can select enabled `mistral-work` or
`mistral-priv` profiles as an alternative native Vibe adapter. Other vendor changes
retain their existing adapter restrictions. Work/private names identify separate
Mistral accounts, not Vertex authentication.

Creation uses the stock broker to initialize `~/ac-agents/projects/PROJECT/db.sqlite` and its
five-worker registry. Eight profiles have separate native homes, workspaces, IPC
and container names. Native role state is separated by assigned account profile,
so changing accounts does not reuse another profile's credentials. Stop an active
project before changing its assignments, then start it again. The editable
singular `assistant-prompt.md` contains the
project goal and all role prompts; only the goal and the selected role section
are rendered into each container. Existing project state is not overwritten.
Names accept 1–40 lowercase letters/digits, underscores and hyphens, beginning
with a letter/digit; traversal and symlink project paths are rejected.

Start checks saved subscription/OAuth credential format for all required role
account boundaries before starting services, then launches all eight native CLIs
without an initial work prompt. Login directories remain outside projects; only
missing provider credential files are seeded into each role home. Existing role
refresh state is preserved. This preflight cannot establish remote token validity.
Native onboarding, workspace trust and Codex hook approval are not bypassed.
Native Mistral team support uses the pinned Vibe 2.26.0 harness, stock broker MCP
and native lifecycle hooks. Mistral credentials and native state stay inside the
selected account and role boundaries; no paid API fallback is selected silently.
An upstream integration contribution remains a separate follow-up.

To use Mistral, run `~/ac-agents/bin/team setup` to enable the intended profile,
then `cd ~/ac-agents/model-environments/mistral-priv && ./login` (or
`mistral-work`). Stop the project before editing its JSON role mapping, for example
`"builder": "mistral-priv"`, in `projects/PROJECT/project.PROJECT.config`; run
`team preflight PROJECT` before starting again. No default role assignment changes.
Saved credentials establish local login evidence, not model entitlement.

The certified Podman image build extends the existing credential-free
`assistant-team-vibe:2.26.0` base into `assistant-connector-mistral:2.26.0`;
work/private profiles share immutable program files and keep separate credentials.

The user target `assistant-connector@PROJECT.target` orders that project's broker,
gateway and native container services. Project targets are not enabled at boot.
Stop/restart affect only that project. Each role keeps its mounted native home,
workspace, credentials, history and project database. Stop saves the native
conversation identity; start resumes that exact conversation for the same role
and account profile, without submitting a new task prompt. Fresh roles begin new
conversations. Missing or ambiguous saved history fails clearly instead of silently
starting over; selection never guesses the newest conversation.

This restores saved conversation context, not process memory or an in-flight tool
action. Stop between tasks when practical. Expired credentials, workspace trust
and native tool approvals can still require operator attention; resume does not
grant additional permissions or refresh authentication automatically.
Only four collaboration roles join its broker; the observer and connector roles
remain separately scoped. Observer snapshots/private report delivery remain manual,
and external connector tools and automated orchestration remain unconfigured.
Every user-facing lifecycle/viewer/attach command requires a project name.

The home README documents these commands and project-specific prompt/review
operations. Update this layer with `--tags project_framework`. Explicit offline
project validation uses disposable projects and dummy tmux harnesses only; no
provider credentials are fabricated or native models invoked.

### Vertex login prerequisites

Both work Claude and work Gemini use Google Vertex AI. Their profile-local login
helpers configure the project, region and explicit model, then run the Google
Cloud ADC login flow. They preserve that provider configuration when credentials
are cleared. Work role containers receive only their selected profile's ADC and
provider settings. Personal profiles do not inherit Vertex authentication.

The separately gated `vertex_auth` role installs the Cloud SDK only when explicitly
authorized. SDK installation remains pending in the current development setup;
no Vertex login, cloud API enablement or model request is performed automatically.
Cloud billing, model access and quota must already be available to the operator.
Disabled work profiles do not block projects assigned entirely to other enabled,
authenticated profiles. Work projects require the chosen backend to be ready.

### Shared project artifact workspace

Every project has `~/ac-agents/projects/PROJECT/workspace`, mounted at `/workspace/shared`.
Team workers and scoped connectors can read/write shared artifacts; private readers do not
read them. Their native homes, credentials and role instruction files remain
separate. The full prompt file and private connector contexts are not shared.
Only explicitly authorized project results may be published from connector roles.
Their general native tools remain disabled pending scoped external tools.

Codex uses native workspace-write with on-request approval for project work.
Prompts ask agents to coordinate file/task ownership through the orchestrator and
avoid concurrent edits; no custom locking system is introduced. The separate
project_workspace Ansible role adds missing directories without modifying their
contents. Active containers are preserved and acquire new mounts on a normal
project stop/start. Stopped definitions are rebuilt only when mounts differ,
preserving all bind-mounted data. No images, dependencies or VM resources change.

### Validation and current limits

All eight local installations pass host-native version/help checks. Native
project sessions require usable saved credentials; installation does not launch
models. Tests cover scoped configuration and login paths, work/private credential
seeding, retained refresh state, hidden prompt extraction and project lifecycle.
Live checks use disposable projects and dummy sessions to validate communication,
read-only observer access and persistent state without provider model requests.
These checks do not establish all providers' account validity or entitlement.

The VM remains at its approved allocation. Idle containers use little memory;
concurrent native/model/build workloads remain unmeasured. Review free storage
before further image builds or substantial workspace growth. No memory or
filesystem expansion was performed.

### Deployment access and diagnostics

The operating workflow separates development from access to authenticated
environments: develop and review repository changes here, then have the operator
deploy to their own destination and perform provider logins there. Deployment
must not require model credentials or give this development agent destination
access. Existing development access is retained; it is not a security boundary
for the current VM.

The portable user-operated deployment path supports the same roles for local and
remote Ansible connections. That path and unified target-side
`~/ac-agents/environment-logs` are being implemented. Diagnostics will cover deployment,
setup, authentication outcomes and service/container lifecycle using protected
operational metadata. They must exclude credentials, conversations, prompts and
raw model output. Failures before a target connection exists require a protected
local fallback, transferred to the target when reachable. Sharing a sanitized
diagnostic export does not grant destination access.

### Release policy and future work

The first release will be `0.0.1` after outstanding implementation, validation,
documentation and reproducibility checks are complete. After that release,
feature commits increment the minor version and reset patch; all other commits,
including documentation commits, increment patch. Installed version and commit
metadata belong in diagnostics. Release automation is still being prepared.

[Future work](TODO.md) distinguishes required later work—custom roles based on
the default templates and an upstream Mistral contribution—from optional custom account
contexts and multiple environments. Multiple environments are not supported now;
use separate Linux users for isolated environments.

Personal Gemini uses the official pinned Antigravity CLI in `~/ac-agents/model-environments/gemini-priv`:
run `./login`, complete its personal Google browser/code authorization yourself,
then exit the CLI to see the saved-auth result. The detector recognizes the native
nested OAuth token file. An interrupted TUI reports saved/unverified only when new
valid credential evidence was written; unchanged existing credentials are explained
without demanding another login. Neither condition proves remote model access.
`./agy` launches the native CLI;
`./login --clear` removes this profile's local authentication. The work profile
continues to use Gemini CLI through Vertex. No old account data is migrated.

Antigravity chooses native file token storage in SSH/container environments;
GNOME packages are not required. Directories are 0700 and launcher umask is 077.
These are local file permissions, not encryption at rest, and do not protect
against root, sudo or other processes running as the runtime user. Deployment
never signs in or reads/copies existing credentials. Saved authentication does
not prove model access. No client-ID bypass or automatic paid API fallback is
configured. Assign `gemini-priv` to the challenger in `projects.PROJECT.config` to use
Antigravity 1.3.1. Its existing pinned executable is mounted read-only inside the
Gemini connector image; the native MCP server lives in `.gemini/config/mcp_config.json`.
A small lifecycle adapter translates native `PreInvocation` and `Stop` events into
scoped broker state and addressed context. Partial stops remain busy. Role launch
seeds only a missing private native token; existing role refresh state wins. Work
ADC, Vertex settings and provider API keys are not used by this launch. Native
approval remains enabled, and no credits/paid fallback setting is imported.

Login wrapper status, outcome and error messages use the `[AC-Agents]:` prefix; native vendor output keeps its original format.

Login results include provider-specific next steps. Failed personal Gemini access directs the supported Antigravity migration; failed Vertex setup identifies scoped SDK/configuration prerequisites. Saved credentials remain explicitly unverified for model access.

## Deploy independently

Follow [DEPLOYMENT.md](DEPLOYMENT.md) to initialize your own encrypted destination settings and run the complete role chain on this same host or a remote host. Destination access stays with the operator; no coding-agent access or model login is needed. Controller connection-failure metadata can be replayed to the target later. The normal AAP fresh installation completed after a configuration-only recovery; the separate portable local/SSH runner has not been exercised against another fresh target.

Use `python3 src/bump-version.py --help` for the version maintenance helper. Formal releases require pushing the annotated version tag and publishing the matching GitHub release; branch version increments alone are not published releases.

Vibe browser sign-in uses a scoped manual browser handoff on headless hosts so the native authorization polling continues. Open the native displayed URL manually; the wrapper neither handles codes nor bypasses provider authorization. Existing failed sessions must be exited before retrying.

## Fresh cloned VM storage

New Linux VM provisioning defaults to a 20 GiB cloned disk, with the desired size recorded in encrypted deployment settings. After guest setup, `linux_root_growth` expands the direct last GPT root partition and XFS filesystem to use the clone's available capacity. It saves a protected partition-table backup before growth and validates the partition start, type and identity. Reruns are idempotent; unsupported filesystem/mapping layouts fail before mutation.

The current running VM had already been expanded to a 50 GiB virtual disk and roughly 49 GiB root filesystem, with about 41 GiB free at verification. It is preserved without shrinking or another reboot. The default for future clones is 20 GiB. No separate additional-disk resize command is provided. Protected backup files remain on the existing guest; future automation backups are private under `/var/lib/assistant-team/storage-backups`. A partition-table backup is not a data backup, and XFS growth cannot be reversed by shrinking.

The root-growth role passed an unchanged rerun on the expanded guest and ran during the fresh 20 GiB AAP deployment.

## Work Vertex login

The approved local Google Cloud CLI 588.0.0 is installed in both work profiles with separate Cloud SDK configuration/ADC paths and shared immutable program files. Run `cd ~/ac-agents/model-environments/claude-work; ./login` or `cd ~/ac-agents/model-environments/gemini-work; ./login` to enter your own project, region and enabled model ID, then complete native ADC authentication. No login, API enablement, billing change or model call ran during installation. Gemini's native selected/enforced auth type becomes Vertex after completed ADC login, preserving unrelated hooks/settings.

The immutable versioned SDK archive is checksum-pinned. Its payload was verified identical to Google's rolling archive that matches the published checksum, avoiding use of one archive's checksum for a differently packaged tarball. SDK verification checks the installed release exactly and removes the owned staging download. Independent deployments install this selected dependency only when their encrypted operator configuration enables it.

## AAP-only fresh deployment validation

`src/deploy_complete_linux_vm.yml` provisions an isolated VM from its own Vault-encrypted definition, fully updates it, grows the cloned root filesystem and installs the entire environment through normal AAP jobs. The companion configuration directory keeps the test definition separate from the existing deployment. Use a dedicated job template with the hypervisor inventory, machine and Vault credentials, and the pinned certified collection available in its execution environment. Do not retain obsolete disk-size overrides.

After provisioning succeeds, recovery must skip the `provision` tag: select the same `deployment_vm_name` and rerun with `guest_config`; the guest address comes from live AAP inventory. This protects the existing disk and domain. Installation validation uses disposable dummy harnesses; it neither copies provider credentials nor invokes models. The fresh AAP deployment originally completed through configuration recovery job 1376. A later clean end-to-end run, job 1394, completed in one pass at version 0.9.1 with no recovery or retry; no provider credentials or model calls were used. See [DEPLOYMENT_TEST_RESULTS.md](DEPLOYMENT_TEST_RESULTS.md) for the tested snapshot, safety checks and limits. AAP project revision metadata is recorded when available.

Vertex Claude model selection expects a complete enabled Vertex model ID, such as `claude-opus-5`, rather than `Opus` or `Opus-5`. The example is not an access check: availability depends on the operator-selected Google project and location. Invalid input now explains the format before retrying.

Configuration-only AAP recovery retains separate encrypted SSH and sudo credentials; it does not assume that their passwords match.

Fresh native installations install the launcher dependency before checking CLI versions. Recovery rechecks every context, including contexts with installation metadata from an interrupted run, without authenticating or invoking models.

Deployment input tests execute the VM role with isolated fixture data; they do not require the development Vault or its password file.

## Repeatable quality checks

Use the already-installed Python 3.12, Ansible and ansible-lint with the pinned
certified collection available and an external Vault password file:

```sh
export ANSIBLE_VAULT_PASSWORD_FILE=/private/vpf
python3.12 src/check-quality.py
```

The command runs tests and production-profile offline lint, preserves failure
exit codes, and installs nothing. `--tests-only` omits lint; VM input tests still
require an installed Ansible executable. The local pre-commit configuration uses
this same command if the operator already has pre-commit; pre-commit was not
installed automatically. A manually dispatched GitHub workflow targets a trusted
self-hosted runner labelled `assistant-team-quality`, provisioned with the same
tools, certified collections and external Vault access. No runner is registered
or cloud secret configured by this change; CI execution remains pending operator
runner setup. Its checkout action is pinned and does not retain a Git credential.

### Optional local APME evaluation

[APME evaluation](docs/APME_EVALUATION.md) records the completed full-codebase
Native/OPA/Ansible scan and optional dependency-check coverage. Certified content
was provisioned from its verified original artifact. Findings require contextual
review; unavailable or unauditable checks are not passing results. Read-only scans
are authorized, and relevant fixes may follow assessment. Production lint remains
the established gate; no automatic source remediation or AI request was made.
The subsequent [Ansible readability review](ANSIBLE_GOOD_PRACTICES.md) preserves
command behavior while clarifying shell parameters and internal result names.

## Disposable deployment test lifecycle

`src/retire_test_linux_vm.yml` performs a read-only preflight by default using its separate encrypted retirement definition. Its dedicated normal AAP template removes the selected second test clone only when explicitly launched with `retire_test_execute: true`. The role verifies exclusive disk ownership, refuses source-image or shared disks, uses graceful shutdown, and checks preservation of all other domains and the golden image. The fresh deployment definition selects the next test clone with an empty recovery address; configuration-only recovery remains available after successful provisioning. No provider credentials are copied or model inference performed by this test.

Existing legacy project prompts can be converted explicitly with the project-framework
role variable `project_framework_migrate_prompt_projects`, a list of project names.
Migration retains active goal and role instructions, converts meaningful Markdown
heading text to active plain text, and comments out the known rough-template guidance.
It writes a protected backup beside the project prompt before atomic replacement.
The default empty list leaves every existing project unchanged; no sessions restart.

Human-readable runtime diagnostics are in `~/ac-agents/environment-logs/events.log`, alongside
`events.jsonl`. Follow them with `tail -f ~/ac-agents/environment-logs/events.log`. Both use
matching event IDs, protected permissions, and a 1 MiB rotation with three backups.
Failure guidance is fixed safe text, not raw native output; use the user journal
for detailed service diagnostics. Deployment transfers also provide protected
`deployment-<run-id>.log` alongside JSON, retaining up to 32 runs. Diagnostic exports
remain validated JSON-only; arbitrary text files are never exported.

The editable default template for new projects is `~/ac-agents/conf/templates/assistant.prompt.md.template`.
Creation copies its role instructions into the new project; existing project prompts
remain independent. Deployment preserves operator edits and migrates the old home-level
template without overwriting an existing destination. Conflicting paths require operator review.

### Restore a retained archive

Run `~/ac-agents/bin/team unarchive example-0910260800` using the archive directory name.
This copies its complete project state to the same dated project name and keeps
the original archive unchanged. The exact target is enabled but left stopped;
start it explicitly when ready. Structured configuration and generated role
instructions use the new identity; user prompts, artifacts, provider state and
conversation history are preserved. Broker sessions use the new instance name at
startup; stored agent identities and container-internal MCP paths remain valid.
Legacy plain archives gain their recorded archive timestamp, or directory mtime
when no metadata exists. Existing destinations, unsafe links, malformed archives,
and existing instances/containers refuse restoration before publication. Failed
restores roll back new files and enablement. Long dated names are checked against
the actual Unix socket path limit; use a shorter project base before archiving if
needed. No model calls or automatic service startup occur during restoration.

Before archiving a restored dated project again, use `rename-project` to choose a new logical name: the retained archive already has its exact current name.

`~/ac-agents/bin/team rename-project OLD NEW` stops OLD when necessary, removes only its stopped
containers and forgets its old named systemd instances, then renames the project
directory and home assignment config. It updates structured project identity and
generated role instructions, preserving editable prompts, workspace artifacts,
conversation history and native authentication. The new target preserves OLD's
enablement and remains stopped; start it explicitly with `~/ac-agents/bin/team start NEW`.
Existing new paths/configs, containers, loaded instances or excessive Unix socket
path lengths refuse the operation before shutdown. Partial rename failures roll
back directories, config and generated instructions where possible; an incomplete
rollback reports retained paths rather than overwriting them. Do not run lifecycle
commands or edit the same project's config concurrently.

Project rename also rolls back unexpected rendering failures and terminal interruption; the restored old project remains stopped.


Unarchive preserves existing relative links only when their targets stay inside
the retained project. It rejects other external, dangling or cyclic links. In
Codex native homes only, the regenerated `.codex/tmp/arg0` and
`.codex/app-server-control` scopes are omitted from the restored copy; the
archive remains unchanged. An exact daemon `current` pointer under `/home/agent`
is rewritten to a relative link only when it maps to the same native home's
retained release-cache directory. The staging tree is checked before publication
or target enablement. Credentials and other native state are preserved.

The exact Codex `.codex/app-server-daemon/daemon-updater.sock` is also omitted
from the restored copy when it is a socket; an ordinary file at that path is kept.

Gateway listeners on SELinux hosts use an explicitly permitted container socket
context at socket creation. The host process keeps its own context, the previous
thread default is restored before asynchronous work, and private per-role mount
labels and token checks remain in force. This resolves Unix `connectto` denials
that inode relabeling alone cannot fix. A gateway restart may stop dependent
containers; coordinate activation with the operator rather than restarting a
live team merely to apply the change.

`team stop NAME` blocks until the named target, broker, gateway, container service,
containers and IPC listeners have stopped. It preserves enablement and project
data. A pending shutdown is completed before `team start NAME` submits a start;
`team restart NAME` performs a complete stop followed by start. Commands have a
bounded wait and fail clearly if shutdown cannot be verified. This avoids a fast
stop/start canceling remaining shutdown jobs. `team status NAME` includes dependent
service state in its project summary.

Codex CLI updates are centrally managed through pinned Ansible installations and
image rebuilds. Generated role configs and managed launch commands disable the
startup update check using `check_for_update_on_startup=false`; this avoids an
interactive npm update attempt inside a read-only container. Existing operator
TOML is preserved, and the command override applies without rewriting it. Native
host wrappers use the same policy to preserve their managed installation version.
See the [official Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).

Authentication troubleshooting: saved credentials or a successful `codex login
status` do not prove the provider accepts a session's actual requests. A sign-in
screen or HTTP 401 needs operator authentication/access investigation; re-login
may be necessary, and controls must not be bypassed. Native first-run onboarding
(such as theme or workspace trust) is separate from provider login and from tool
approvals. Inspect the affected tmux pane locally without exposing credentials.

Codex role containers launch with `--no-daemon`: each container owns the session
lifecycle and does not need a shared background server. This supported CLI mode
was verified during native startup troubleshooting. It does not replace login,
hook trust, sandbox or approval checks. Host native wrappers retain their normal
daemon behavior.

For Gemini work on Vertex, enter the exact provider model ID. The current
Gemini 3.1 Pro identifier is `gemini-3.1-pro-preview`, including the suffix;
`gemini-3.1-pro` is not the published identifier. Confirm model availability for
your project/location in the [official Google model reference](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-1-pro).
The login prompt checks identifier format, not remote model access. Keep the
selected ID in the local work profile's `.vertex.json`; work role launches copy
that configuration into the selected role home. Provider authentication files
remain outside Git.

Before handing over the first project task, attach each role with
`~/ac-agents/bin/team attach NAME ROLE` and finish its native first-run screens. Review theme,
workspace trust, hook trust or requested tool permissions in that role's CLI.
These steps are separate from provider authentication; saved credentials and
login status do not prove actual provider requests succeed. Once the roles reach
their normal prompts, attach the orchestrator to give the project task. Manual
onboarding does not change the team's tool-approval policy.

The Gemini MCP result adapter uses the shared `container_file_t:s0` file label
so focused updates work in existing read-only container mounts. Gemini reloads
MCP clients from its cached startup configuration: after changing the MCP command,
resume its saved native session before checking the new connection.

Installed acceptance confirmed the native Gemini session can read its inbox, list
participants and reply to its original readiness ask through the adapter. This
followed a controlled saved-session resume and one-time approvals for those exact
broker tools; it does not establish automatic wake-up or unattended permissions.

A bounded installed check also verified automatic idle ask wake-up: the stock
broker notification started a Gemini turn, its exact reply tool was approved
once, and the waiting orchestrator received the correlated response. Earlier
schema-error messages remain historical conversation entries. This test does
not establish unattended approvals, busy-queue recovery or tell-only wake-up.

The remaining installed communication acceptance cases are tracked in TODO: busy
roles, tell-only wake-up, queued recovery and approval-blocked delivery.

Antigravity team integration follows its official [MCP configuration](https://antigravity.google/docs/mcp?tab=cli)
and [native hook contracts](https://antigravity.google/docs/hooks/). It retains the
current broker and tmux architecture; it does not introduce ACP or change native
approval policy. The separate `antigravity_team` role verifies runtime dependencies
without mounting credentials or enabling network access.

Private Antigravity credential seeding rejects symlinked directories and token
files. Directory-descriptor traversal and exclusive publication prevent a prior
role session from redirecting the copy into a shared workspace or outside its
account boundary. Existing regular role credentials remain authoritative.

The native Antigravity integration is deployed and its isolated dependency probe
passes. A fresh role still requires the operator's terms and data-use choice; this
choice is not inferred from saved login tokens or copied onboarding flags. Native
model access and wake/reply acceptance remain pending until that screen is resolved.

`team status NAME` includes each role’s account profile (for example `gemini-priv`)
and configured model. These are configuration labels, not verified provider model
versions or entitlement. A missing explicit model is shown as `harness default
(unverified)`. Status does not run inference, inspect credentials or send terminal input.

`team watch NAME` colors sender/recipient role labels on interactive terminals;
message text stays plain, and available question correlation IDs remain visible.
Redirected output, `NO_COLOR` and `TERM=dumb` disable color. Restart only the watch
viewer to pick up formatter updates; the project team can keep running.

`team watch NAME` now prints the last 50 communication entries and exits.
`team watch NAME -20` prints the last 20 and exits. `team watch NAME -f` follows
only new entries; `team watch NAME -20 -f` prints the last 20 then follows.
Options may go before or after the project name: `team watch -200 -f NAME`
and compact `team watch -200f NAME` both show 200 entries then follow.
Counts are 0–10000; either flag order works. This changes the earlier bare-watch
live-follow default. History is chronological by message ID, including asks and
replies once each. Follow subscribes before taking its history snapshot and skips
queued events already included in that snapshot. The existing upstream live
stream can drop notifications for an excessively slow viewer; it is not a durable
subscription. History reads only the project’s message table, with no model calls.
## Codex nested sandbox on SELinux

Codex role containers use a dedicated constrained SELinux domain on supported
RHEL hosts with SELinux enforcing. The separate `codex_sandbox` role loads its
reviewed CIL policy through the certified RHEL system roles collection and
explicitly activates policy changes. Existing standard container domains remain
unchanged. Rootless containers retain a read-only root, dropped capabilities,
no-new-privileges, seccomp and MCS isolation; native workspace-write permissions
and protected workspace paths remain enforced.

The domain preserves relevant original container policy access and adds only
private nested devpts mounting and device/tmpfs filesystem remount permission
needed by the native Bubblewrap sandbox. These SELinux grants are filesystem-type
wide rather than path or remount-direction specific; rootless user/mount
namespaces and locked inherited read-only mounts constrain their effect.
They do not grant host capabilities, disable labeling, or approve execution
outside the native sandbox. A guarded repair can replace only an explicitly
selected Codex builder and resume its verified saved conversation; other roles,
authentication and workspace content are preserved.

Validation ran the actual native sandbox without inference: shared workspace
writes succeeded; writes into the writable outer home and protected `.git`,
`.agents`, `.codex` and `.aws` paths failed, and network socket creation failed.
Outer capabilities stayed zero, no-new-privileges and seccomp stayed enabled,
and the dedicated domain retained nonzero MCS categories.
The approved install-prefix layout is currently **source only**. The existing deployment remains on its earlier home-level layout; do not apply these playbooks to it yet. Fresh installs use `PARENT/ac-agents`, with PARENT defaulting to the destination runtime HOME. `--prefix /absolute/parent` selects a destination parent for both local and remote deployment; AAP uses `assistant_install_prefix` or its encrypted definition. See [INSTALLATION_MIGRATION.md](INSTALLATION_MIGRATION.md) before any legacy migration.

Fresh and portable environment deployment include `codex_sandbox` after Podman
host preparation and before container creation. After native profiles, project
configuration and Vertex setup exist, `native_auth_vault_restore` automatically
restores missing bootstrap credentials from the encrypted companion snapshot.
It never overwrites existing credentials or starts/restarts projects. Automatic
permission management remains a separate design task; the host-to-host bootstrap
transfer remains an optional explicit operation.

Fresh deployment also verifies the scoped Antigravity executable without authentication or inference after installing the native profiles. The model-free deployment checks verify private readers have no shared workspace mount and that their SUMMARY.md exists.

Test-clone retirement now requires an exact authorized name in the encrypted
retirement definition, in addition to exclusive disk ownership and preservation
checks. Fresh deployment clears recovery addressing and discovers the new clone
by its own MAC address; it never reuses the retired guest as a recovery target.

Retirement disk inspection reads file metadata only; it does not hash entire
virtual disks because preservation checks use inode, size and modification time.

## Selective bootstrap authentication replication

A dedicated Ansible/AAP playbook can preflight and selectively restore enabled
bootstrap profiles into a fresh installation without replacing existing target
credentials. See [the transfer guide](docs/AUTH_TRANSFER.md) for the exact file and
config-field manifest, encrypted endpoint bindings and separate bounded model
checks. Model authentication remains outside this code repository; encrypted
snapshots are now authorized in the private companion secrets repository.
Fresh deployment instead uses the encrypted bootstrap snapshot automatically;
it does not require the source VM. See [the replication guide](docs/AUTH_REPLICATION.md)
for refreshing that snapshot when credentials change.

The auth-transfer transport is verified through an actual local Ansible fixture:
metadata-only preflight, six-context missing-only restore and idempotent rerun.
Explicit JSON serialization preserves native credential documents across Ansible
templating. These disposable checks do not access real model authentication.
The [team review backlog](TODO.md#team-source-review--review-only-not-approved-fixes) preserves findings from an older pinned source snapshot for reassessment against current code. These are review items, not approved implementations or a complete audit.

Mistral bootstrap profiles use the installed native Vibe harness metadata; the
transfer accepts its `vibe` flavour while keeping `mistral-work` and
`mistral-priv` credential boundaries separate. Native team assignment is available
for the four visible roles; authenticated model access still requires verification.

Source authentication capture accepts only the historical labels `gemini` for `gemini-work`, `codex` for `codex-priv`, and `mistral` for `mistral-priv`. Provider and harness-flavour validation remain strict; destination installations must use canonical profile names. No source metadata is rewritten.

Fresh-account preflight normalizes a missing passwd record to an empty list before inspecting legacy home paths. This avoids Ansible non-native templating turning None into an empty string and accidentally executing checks before the runtime user is created. Existing-account migration protection remains in force.

Fresh deployment now selects the required `deployment_vm_name` survey value and ignores historical clone/recovery bindings in the encrypted infrastructure definition. Configuration-only `guest_config` runs instead resolve the selected host from live AAP inventory; they never recreate its disk or domain.

An optional encrypted deployment `enabled_profiles` list seeds the initial environment account selection before project validation. Empty/default leaves the existing automatic installed-profile behavior unchanged. The seed uses the strict eight-profile schema and preserves existing environment.conf and operator choices unless reconciliation is explicitly requested. Use `project_profile_selection` for a focused configuration-only run; an existing configuration requires explicit reconciliation instead of automatic reseeding.

`project_framework_reconcile_profiles: true` is an explicit operator opt-in to replace the existing selection with the provided nonempty list. It is false by default and is never inferred from source authentication or enabled automatically. Confirm ownership of current configuration before choosing it; credentials and projects are not copied or restarted by this task.

Personal Antigravity bootstrap installs its shared scoped launcher and required helpers before publishing agy/gemini/login symlinks. This works for fresh native_auth deployment and standalone antigravity_auth execution without forcing dangling links or reading authentication.

A rejected private Codex bootstrap cache can be recovered explicitly from a known same-account archived builder session using [the focused recovery guide](docs/CODEX_AUTH_RECOVERY.md). Validation-only is the default; replacement needs explicit execution and refuses mismatched identities, contexts, unsafe paths and active credential writers. No source cache is changed and model access remains unverified until a separate bounded check.

[Private Claude recovery](docs/CLAUDE_AUTH_RECOVERY.md) separately validates an explicitly bound archived private-connector cache against destination account and organization metadata. It preserves both account metadata files, copies only the existing-target credential on explicit execution, and allows expired access when a refresh token is present. A later bounded native check must establish usability; the playbook makes no model or refresh call.

Private Claude recovery also recognizes the exact native target cache with empty access/refresh strings and correctly typed remaining native fields after a failed login check. This exception applies only to the destination; source refresh-bearing validation and matching account/organization metadata remain mandatory. Arbitrary empty documents, malformed fields and API-key fallback records are refused.

## Attach readiness

`attach PROJECT ROLE` checks the selected container and native tmux pane first.
For a created/stopped project it recommends `team start PROJECT`; for an absent
role in an otherwise running project it recommends `team launch PROJECT ROLE`.
Transitional/failed states point to `team status PROJECT`. Attach never starts a
project, launches a model or changes permissions implicitly. A live role remains
attachable for diagnosis even when another role or service has failed.

Help groups environment/discovery commands and project commands separately,
with entries alphabetized by command name (ignoring leading option hyphens).

### Authentication deployment acceptance

Automatic encrypted-vault restore was verified through AAP with six enabled
profiles in a disposable destination and an unchanged rerun. Existing installation
credentials were preserved. The dedicated refresh job passed with pinned GitHub
SSH trust, verified controller TLS and a snapshot-scoped maintenance identity.
Provider/model access was not invoked or inferred from saved credentials.

### Complete fresh deployment acceptance

AAP job 2104 completed the full clean installation at release 1.4.4 in 31.6 minutes,
including six automatic authentication restores, full OS updates, CLI checks and
disposable project isolation. The guarded prior-clone retirement preserved the
original installation and every other domain. No model inference was performed.
See [deployment test results](DEPLOYMENT_TEST_RESULTS.md) for scope and evidence.

## Inventory-governed VM deployment and teardown

AAP inventory is the source of truth for VM identity and production protection.
Each managed host has an explicit `assistant_vm_name` binding and belongs to
`assistant_team`; membership in `prod`, including inherited membership, prevents
teardown. Missing, ambiguous or incomplete inventory results fail closed. The
lifecycle jobs read live inventory over verified HTTPS using a dedicated
nonadministrator credential scoped to that inventory. Launch surveys accept only
the target fields; arbitrary extra variables are disabled.

- **Assistant Team Fresh Deployment Test**: enter `deployment_vm_name` and leave
  job tags empty for a complete new installation. Infrastructure and authentication
  still come from encrypted companion snapshots; selecting another name needs no
  Vault edit or snapshot synchronization. Existing inventory/domain/disk names
  are refused. Provisioning registers the discovered guest in inventory before
  configuration; selected configuration-only tags use its inventory address.
- **Assistant Team Disposable Test Retirement**: enter `teardown_vm_name`.
  `retire_test_execute: false` runs safety preflight; `true` shuts down and removes
  only the selected clone and exclusive disk. Production membership is rechecked
  before deletion, and the inventory host is removed only after preservation
  checks succeed. The original installation cannot be deleted by this job.
- **Assistant Team Linux VM Shutdown**: enter `shutdown_vm_name` to request graceful
  shutdown and wait for it, preserving every domain definition and disk.

Use `src/configure_vm_lifecycle.yml` to reproduce the surveys, credential injection
and inventory groups. Supply the dedicated inventory token and trusted CA through
private files, alongside explicit existing AAP object bindings; see its role README.
Mark a verified deployment as production by placing its host in inventory group
`prod`. Production marking is a separate inventory action after acceptance; it
is never inferred from a VM name or stored in libvirt metadata.

Lifecycle controller reconciliation normalizes numeric AAP resource identifiers,
so an unchanged repeat setup does not rewrite job templates.
## Native recovery firewall prerequisites

Source version 1.11.14 adds source authentication in `65a11ce`; saved AAP
configuration and live execution still require their normal integration checks.

Recovery deployment and retirement require `aap_hactar_source_revision` and
`hactar_source_public_ip` from the existing protected configuration. The latter
is the independent production/source identity, never derived from the recovery
target. Prepare the existing `redhat.rhel_system_roles:1.120.5` dependency in the
calling EE through PAH. Before storage operations, the same pinned shared
implementation compares native firewall state with current CaC under its
temporary transaction lock. This preflight is read-only and stops on drift;
it does not invoke the retired host helper or reapply policy implicitly.
Release and retirement retain their existing provenance and credential checks.
The private task checkout receives `hactar_source_git_token` only from the
existing encrypted environment/fresh/retire definition. The playbook binds that
leaf separately from strict VM and recovery provenance; existing Vault and
ciphertext-file credentials remain unchanged. The fixed-repository Git header
is process-local, and the allocation writer's `CAC_GIT_TOKEN` is preserved.
Never save this reader in plaintext Job Template variables.
Offline consumer checks do not establish a live migration or fresh AAP run.
