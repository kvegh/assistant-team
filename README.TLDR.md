# assistant-team: TLDR

Published documentation patch **2.1.1** restores the deferred UBI 10 image
rebuild in [TODO.md](TODO.md), without changing the application, image bases or
deployment behavior. Commit `6bc88837ab3532af52bec14e62c0fe4557121a76` was
independently matched on remote main.

Functional source checkpoint **2.1.0** added protected deployment receipts and shared VM consumer
evidence; the application is unchanged. Remote publication is verified in the
[decision history](design_decisions_history.md); live deployment/removal acceptance
remains unverified.

Shared VM consumer identity uses actual libvirt capabilities host UUID plus
domain UUID in the existing encrypted AutoDeploy registry. `referenced_vms`
contains the full verified guest record, separately from creation provenance.
This producer captures new guests and exact owned reruns; it refuses unknown
pre-existing guest bootstrap. Only the last AAP-instance/project consumer may
retire a proven deployment-created guest as a complete volatile unit.
[Decision and scope](README.md#shared-vm-consumers-across-aap-instances).

Working source adds protected VM creation receipts to tracked Deploy UseCase runs
for the combined Remove UseCase workflow. Unknown existing guests are rejected;
owned reruns require exact identities, and completion requires the existing
model-free functional test. [Scope and limits](README.md#deployment-only-removal-receipts).
The earlier 12-test receipt suite passed before provider tracking; four affected
provider/reference cases now pass on core 2.20.10. Publication and live removal
acceptance remain separate.
A deployment-created VM retires as one volatile unit, including later workload
data/snapshots; pre-existing VMs, separate workload-created resources and shared
backend/base images remain preserved.
Removal intentionally holds if retained VMs coexist with outside-VM effects or
hooks without sharing-aware reversal proof. This installer currently emits no
such effects/hooks; its application changes stay inside the guest.

Historical label-patch checkpoint: public **2.0.2**, private **0.5.1**, included in
current public **2.1.0**. The selected
AAP label is `assistant_team`; owned inventory metadata now declares it alongside
the already-labelled templates. Live application is a separate verified step.
See [label scope](README.md#project-labels--source-202).

Inventory-reader checkpoint: **2.0.1**, paired with private
**0.5.0** and AutoDeploy's standard Git inventory. Native core 2.20.10
reader checks passed; this does not establish a new deployed application test.
See [reader compatibility](README.md#autodeploy-standard-inventory-reader--2026-12-12-1749-cet-source-preparation).

Historical 2026-12-11 publication checkpoint: code **2.0.0**, private
configuration **0.3.0**. The recorded deployed
model-free functional test passed on 2026-12-09; real model access is unverified.
The older generic lifecycle draft and its publication discrepancy are historical;
they do not establish delivery of the current receipt feature. Read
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
