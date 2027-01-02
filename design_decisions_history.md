# Design decisions history

## 2.18.0 — Same Git author identity as the CCNG account — 2027-01-02 02:30 CET

User decision (2027-01-02, exact time unknown, relayed by the coordinating
agent): after "Deploy Assistant Team", the runtime account commits with the
same Git author identity as the CCNG account (the user's own name and
email, "so far"). A parallel TRA change makes "Setup Claude agent" set the
CCNG account's global `user.name` and `user.email`.

Changes: `tasks/tra_secrets.yml` reads both values from the CCNG account
on the VM, fails with "Run Setup Claude agent first" when one is missing,
and sets them as the runtime account's global values. The functional test
checks that the runtime account has both values. The values are read on
every run and are in no repository.

Agent choice — Use `community.general.git_config_info` and
`community.general.git_config` instead of `git config` commands. No
certified collection manages Git configuration. This adds
`community.general` 13.5.0 to `collections/requirements.yml`, the same pin
as the AutoDeploy Base project on the same hub. The alternative, a
`command` task with `changed_when`, needs no new collection but is not
idempotent by module design.

Verification: YAML parse; `ansible-playbook --syntax-check` of
`deploy.yml` and `functional-test.yml` with temporary stub modules for the
collections that are not installed locally. Not run: the AAP project sync
with `community.general`, "Deploy Assistant Team" and the functional test.
Implementation commit: `a39662a9c53084cbfd83dd68f16cee4e3488f85a`.

## 2.17.0 — Trust an MCP certificate authority — 2026-12-27 06:30 CET

Verified on `main` in commit `3845a5d352bd7c75316f0f897381a3522e5d77aa`.

The user approved this change on 2026-12-23 CET (exact time unknown).
The AAP test used a self-signed server certificate directly. The RHEL
system trust bundle did not accept that certificate as a trust anchor.
The role now installs the dedicated CA certificate in the trust store.
The server presents a separate certificate signed by the CA with
`CA:FALSE` and `serverAuth`. Apply private configuration 0.14.0 first.

Agent choice — Check all three TLS inputs before MCP installation and
suppress output from this check to protect the key. Refresh trust after
the CA file changes, before client registration. If registration fails
first, a retry would see an unchanged file and skip the refresh.

Local verification covered the certificate chain, key match, four valid
endpoints, rejection of a wrong host name and the MCP Ansible task syntax.
An isolated CA copy test with a simulated handler changed the file once.
The second run made no changes. The full playbook syntax check requires
the missing `ansible.controller.job_launch` module. The AAP upgrade, real
trust refresh, second deployment and new Codex session remain unverified.

## 2.15.1 deployed and verified on tra-dev-v57 — 2026-12-23 CET

Job 417 — Deploy Assistant Team (AAP v57, launched from this chat through the
v57 API with the token from the AutoDeploy Vault; tra_vm_name tra-dev-v57;
revision `0b25a0c`) succeeded 12:37–12:58 CET: tra-dev-v57 ok=165 changed=27
failed=0. Verified from the job events: Codex slot check passed, codex-work
restored from pool slot 3, MCP SDK installed, MCP server enabled and started,
firewall port opened, certificate trusted system-wide, Codex MCP block
registered, Claude entry already present (skipped), `ansible.mcp` smoke test
listed all five tools. Earlier runs 401 and 411 failed (missing
`cac_repository`; pool slot 3 not yet in the v57 credential). Open: a live
CCNG tool call from a new session; Codex and the self-signed certificate.

## 2.16.0: no guest firewall on the TRA — 2026-12-23 12:55 CET

User decision (2026-12-23, Beads ccng-wd-q40b), verbatim: "internal networks
and disconnected network VMs should have no firewall at all. The hypervisor
firewall protects." The role no longer opens the MCP port with
`redhat.rhel_system_roles.firewall` (added in 2.12.5). That role also starts
and enables firewalld, so it would have turned the guest firewall back on.
AutoDeploy's "Configure RHEL OS" (public AutoDeploy 2.13.0) stops and disables
firewalld on every RHEL guest, including the TRA. TLS and the bearer token
still protect the MCP port. `redhat.rhel_system_roles` stays a requirement
(podman, podman_image, selinux).

Verification: YAML parse. Not run: "Deploy Assistant Team" and its MCP smoke
test on a TRA after "Configure RHEL OS".
Implementation commit: `817d355d9c104504ad5b6b1dbf7683adcc7a1a74`.

## 2.15.1: CMDB key ccng_codex_login — 2026-12-23 CET

User decision (2026-12-23): the CMDB key `codex_login` is renamed to
`ccng_codex_login`. The team's slot logic (`tasks/codex_slot.yml`) counts a
slot as used under `ccng_codex_login` or `assistant_team_codex_login`. Pairs
with AutoDeploy runtime 2.9.0 (`01025da`), TRA use case (`038e991`) and the
renamed keys in the AutoDeploy CMDB. Not run live.

## 2.15.0: Antigravity starts in automatic mode — 2026-12-23 CET

User decision (2026-12-23): all profiles start in automatic mode. Claude,
Codex, Gemini and Vibe already did (2.4.x); Antigravity (`gemini-priv`) was
left in its default mode because 1.3.1 had no reviewed automatic mode. Since
2.14.0 the team runs the newest CLIs (Antigravity 1.6.3 at the time), so the
launch adds `--mode=auto` (reviewed automatic mode since 1.3.5). The plain
skip-permissions mode, which also disables Antigravity's own sandbox, is not
used. The flag was not tested with a real Antigravity run here.

## 2.15.0: GitHub key and Vault password files for the runtime account — 2026-12-23 10:55 CET

User decision (2026-12-23, verbatim): "the CCNG and the assistant team linux
users both have to have the ssh key to access github, and they have to have
the vault password files in ~/vpfs in chmod 400".

Changes:
- New `roles/assistant_team/tasks/tra_secrets.yml` (after the account is
  created): copies the TRA Git key, `known_hosts_github` and every file in
  `~/vpfs` from the CCNG account (`assistant_team_ccng_user`) on the same VM
  to the runtime account (key files `0600`, Vault password files `0400`,
  directories `0700`) and adds the same GitHub SSH routing block. It fails
  with a clear message when the CCNG account has none yet.
- Functional test: GitHub SSH authentication as the runtime account and the
  `~/vpfs` file modes.
- New default `assistant_team_git_key_name: id_tra_git`.

Why: one source for the secrets. The TRA use case already installs the Git
key and (since ai-dev-environment 0.5.0) `~/vpfs/cac` for the CCNG account;
a copy on the VM avoids a second Vault copy of the key or the password in
any repository. Dependency: "Deploy TRA" ("Setup Claude agent") before
"Deploy Assistant Team".
- Suggested by the coordinator, implemented as proposed. Agent choice: copy
  every file in the CCNG account's `~/vpfs` (not only `cac`), so later vault
  IDs need no change here; the check sits at the copy step, after the
  resize, instead of a second early check.

Verification: YAML parse; a local run of `tra_secrets.yml` against
temporary directories (first run changed, second run unchanged, missing
Vault file fails with the message). Full syntax check not possible locally
(collections `ansible.controller` and others not installed). Not run on AAP.
Implementation commit: `1c417d4c83c579745b416a37132378991a3b5006`.

## 2.14.0: newest CLIs, updated at team start — 2026-12-23 10:40 CET

User decisions (2026-12-23, assistant-team chat):
- At team startup all CLIs update themselves, the host-side way ("way 1"):
  `team start` checks the newest version of each CLI, builds a new image when
  it is newer, records it and starts the roles on it; the old image stays as
  a fallback.
- No pinned CLI versions at all, Antigravity included. The UBI 9 base image
  stays pinned by digest.

Changes:
- New `app/routing/cli-versions.py`: version lookup (npm registry, PyPI, the
  Antigravity update manifest), version comparison, the state file
  `~/ac-agents/conf/cli-versions.json` (atomic, mode 0600), image build with
  the deployment's arguments from `agent-connector/build/build-manifest.json`,
  `--version` check of the new image, Antigravity download with SHA-512
  check, cleanup of older versions. Every failure warns; the start goes on
  with the recorded version.
- `project-team.py`: `team start`/`restart` update the CLIs of the project's
  roles after the authentication check, before the units start;
  `ASSISTANT_TEAM_NO_UPDATE=1` skips it; both functional test scripts set it.
- `connector-team.py`: `VERSIONS` and `IMAGE_REVISION` removed; the image
  name, the Claude onboarding version and the Antigravity binary come from
  the state file and the build manifest. A stopped container whose
  Antigravity mount differs from the recorded binary is recreated.
- Role: new `tasks/versions.yml` looks up the newest versions
  (`ansible.builtin.uri`); the images are built with them; `images.yml`
  writes the build manifest, `profiles.yml` the state file. The pinned CLI
  versions and the Antigravity URL and checksum are removed from
  `vars/main.yml`; the Antigravity download takes URL and SHA-512 from the
  manifest. Login copies go to `.install/<version>/`; `native-cli.py` finds
  the Vibe venv from its entrypoint.
- Docs: README (new section "CLI versions and updates", architecture, deploy,
  gaps), README.TLDR, operator guide, `team --help`.

Finding (Antigravity): `https://storage.googleapis.com/antigravity-public/antigravity-cli/latest`
gives only the version; download URLs contain a build number. The strings of
the 1.3.1 binary (inspected, not run) contain the updater base URL
`https://antigravity-cli-auto-updater-974169037036.us-central1.run.app` and
the pattern `%s/manifests/%s_%s%s.json` (Go package
`third_party/jetski/cli/updater`, `GetManifestURLFromBase`).
`<base>/manifests/linux_amd64.json` returns version, URL and SHA-512 (1.6.3;
the SHA-512 matched the downloaded tarball). The 1.6.3 binary has the same
base URL and pattern and still honours `AGY_CLI_DISABLE_AUTO_UPDATE`. Google
does not document this address.

Agent choices:
- Antigravity follows the undocumented updater manifest above (the CLI's own
  update source) instead of staying at a configured version.
- The image revision is read from the build manifest; the duplicate
  constants in `connector-team.py` are gone (one source of truth).
- Login copies in `.install/<version>/`: with unpinned versions a rerun of
  the deployment must install a new copy next to the old one (`creates`
  checks); older copies stay until removed by hand.
- After a successful update, older image tags and Antigravity versions are
  removed, except the previous one (fallback) and the login copy's
  Antigravity version: Claude Code releases almost daily, an image is about
  1 GB and Antigravity 1.6.3 is 375 MB, on a TRA with 60G.
- Update only to a higher release (not on any difference); versions must be
  plain dotted numbers (they become tags and paths); Antigravity downloads
  only from `storage.googleapis.com/antigravity-public/`.
- No update on `team launch NAME ROLE`; an existing image tag is not rebuilt.
- The deployment always looks up the newest versions, so two runs at
  different times can install different versions.
- Antigravity's launch mode stays as it was; adopting `--mode=auto` (now
  available) is a separate decision.
- Local pure-Python check `app/routing/validate_cli_versions.py` (not
  deployed).
- Comment-only Containerfile change without a revision bump (the build is
  unchanged).

Verification: Python compile, YAML parse, Ansible syntax check of
`deploy.yml` (stubbed collections), `validate_cli_versions.py` passed; the
real version lookups of `cli-versions.py` and of `tasks/versions.yml`
(local playbook, read-only GETs) returned claude 2.1.357, codex 0.180.0,
gemini 0.74.1, mistral 3.2.8, antigravity 1.6.3. Not run: AAP job, image
build with these versions, `team start` update on a TRA, functional test.
Implementation commit: `efaf30d`.

## 2.13.0: codex-work login from the AutoDeploy Codex login pool — 2026-12-23 CET

User decisions (2026-12-23, assistant-team chat):
- The credential "AutoDeploy - Codex login pool" holds codex-work (work
  account) logins; all three slots are freely assignable. The AutoDeploy CMDB
  records which consumer uses which slot: CCNG on a TRA as `codex_login`, the
  assistant team as `assistant_team_codex_login` in the TRA's VM entry.
- codex-priv is not used anymore, not even as a workaround.
- The team's Claude roles use Opus 5.5 (private CaC: `claude-opus-5-5`).

Changes:
- New `roles/assistant_team/tasks/codex_slot.yml`, run by a new play of
  `deploy.yml` before the resize: reads the CMDB with its blob SHA (GitHub
  contents API, credential "AutoDeploy - CaC repository"), keeps the team's
  slot or takes the first slot of `codex_login_slots` that no VM uses under
  either key, writes `assistant_team_codex_login` with the blob SHA (only for
  a new slot), and fails on a missing CMDB entry, a doubly used, missing or
  empty slot. Same rule as the TRA use case (ai-dev-environment 0.4.0, which
  now also counts the new key).
- `tasks/logins.yml` writes the slot's login to
  `codex-work/.codex/auth.json` only when the file does not exist (rotating
  refresh token; never overwrite a newer copy), mode 0600, `no_log` switch.
- codex-priv: the version 1 builder default (`V1_DEFAULTS`) and the
  `validate_projects.py` sample use codex-work; the manual saved-login
  refresh loop no longer collects Codex files. The eight profiles stay
  installed; removing codex-priv as a profile would change the profile set
  of the application, its config validation and the images, a larger separate
  change.
- Docs: README (Deploy, Configuration, Codex login from the pool, gaps),
  README.TLDR, `docs/team-config.md`.

Agent choices:
- The CMDB is read with one contents API call (content and blob SHA), not
  with the archive download of the TRA's `tasks/autodeploy-cac.yml`: the
  write needs the SHA anyway, and the CMDB is plain, so the job needs no
  AutoDeploy vault credential.
- The slot play runs before the resize, so a missing slot fails without
  stopping CCNG.
- The legacy fallbacks that name codex-priv for old role configs without an
  `auth_directory` (`project-team.py`, `connector-team.py`,
  `login-result.py`, `unarchive-project.py`) stay: they describe where the
  state of existing old configs lives, not a default for new work.
- A version 1 project whose builder ran on codex-priv now gets codex-work and
  does not carry over the codex-priv state (consequence of the decision).

Verification: Python compile, YAML parse, Ansible syntax check of
`deploy.yml` (stubbed collections), local evaluation of the slot rule with the
current CMDB and two altered copies (kept slot, new slot, double use).
Not run: AAP job, CMDB write, functional test.
Implementation commit: `b830e79`.

## Team configuration reference (2.12.6) — 2026-12-23 CET

The user asked where the new team config format is documented. It was only in
the README section "Roles" and the operator guide, without a full field
reference; the design document still showed the old JSON format. New
`docs/team-config.md`: every key with type, default and limits, team leader
rules, visible/hidden/report roles, the default team, version 1 files and the
error cases, checked against `environment-config.py`. The README links it; the
design document marks its JSON examples as historical. Documentation only.
Commit `4e74a8e` first set VERSION to 2.12.1 by mistake (another session had
released 2.12.1–2.12.5 meanwhile); corrected to 2.12.6.

## 2.12.5: open the MCP port in the host firewall — 2026-12-23 CET

Fix during the first TRA deployment (user direction 2026-12-22: "fix stuff
along the way, the architecture is set"). The fourth "Deploy Assistant Team"
run passed the native idle check; the MCP smoke test (`ansible.mcp` from the
automation node) then timed out in "List the tools". Confirmed cause: the MCP
server ran and listened on all addresses (HTTP 401 without a token on the TRA
itself), but the TRA runs firewalld (zone public: ssh, cockpit, the CCNG proxy
rule) and drops port 8443; from the hypervisor the port did not answer. The
role's comment "AutoDeploy VMs have no host firewall" was wrong.
Change: `tasks/mcp.yml` opens `assistant_team_mcp_port`/tcp in the default
zone with the certified `redhat.rhel_system_roles.firewall` (pattern of the
CCNG deployment). Agent choice: open the port for the internal network
without a source restriction, because TLS and the bearer token protect the
server and the user decision names the internal network as client path; a
source rule would need a new private address variable. Removal: "Retire TRA"
removes the VM; there is still no removal of the team alone (open gap).
Commit: 29ce7e4.

## 2.12.4: team destroy removes read-only directories — 2026-12-23 CET

Fix during the first TRA deployment (user direction 2026-12-22: "fix stuff
along the way, the architecture is set"). After the native idle check,
`team destroy` failed for the disposable test project and left part of it.
Confirmed cause: Mistral Vibe writes its plugin packages into read-only
directories (mode 0500) in the role home; `shutil.rmtree` cannot delete their
entries and stopped halfway (the project was then "not initialized", so a
second destroy also failed). Change: `retire_project` in `project-team.py`
makes such directories writable for the owner before it deletes the project.
Only the project's own tree is touched (os.walk does not follow symlinks).
Agent choice: fix it in the product's destroy path, not only in the test, so
real projects with a Mistral role can be destroyed too. The leftover test
project on the TRA was removed by hand (test data only).
Commit: 98156c0.

## 2.12.3: Node.js harness images include the full ICU data — 2026-12-23 CET

Fix during the first TRA deployment (user direction 2026-12-22: "fix stuff
along the way, the architecture is set"). The third "Deploy Assistant Team"
run passed the lifecycle test but failed in the native idle check: the Gemini
CLI (gemini-work, Vertex) exited with status 1 a few seconds after start.
Confirmed cause: Node.js segfaults (SIGSEGV, core dumps of `node-22`) inside
the harness image. The image installs packages with `install_weak_deps=False`,
which drops `nodejs-full-i18n`, a weak dependency of `nodejs`. Without its ICU
data `Intl.Segmenter` crashes Node; the Gemini CLI uses it when it draws its
screen. The same CLI bundle runs on the host, which has the package.
Authentication, model and limits are not the cause (same crash without
Vertex settings, without limits and without SELinux labels).
Change: `Containerfile.node` installs `nodejs-full-i18n`; the image revision
goes from r1 to r2 (`vars/main.yml` and `connector-team.py`), so the next run
builds new images. Agent choice: install the one missing package instead of
allowing all weak dependencies, to keep the images small.
Commit: bfc2fe6.

## 2.12.2: install play pins the platform Python — 2026-12-23 CET

Fix during the first TRA deployment (user direction 2026-12-22: "fix stuff
along the way, the architecture is set"). The second "Deploy Assistant Team"
run failed in `redhat.rhel_system_roles.selinux` ("Get SELinux modules
facts"): python3-libsemanage was missing for `/usr/bin/python3.12`.
Confirmed cause: the role itself installs Python 3.12 on the host
(`tasks/host.yml`, for the Vibe and MCP venvs); the first run discovered
`/usr/bin/python3.9`, every later run discovers 3.12, which has no SELinux
bindings. Change: the play "Install the assistant team" sets
`ansible_python_interpreter: /usr/bin/python3` (RHEL platform Python).
Agent choice: pin only this play (the other plays run modules that work with
either Python) instead of a host or inventory setting, because the assistant
team owns the Python 3.12 installation. Other AAP jobs on the same TRA host
that use RHEL system roles can meet the same discovery change; that is an
open point for AutoDeploy, not changed here. Commit: 94b62dd.

## 2.12.1: lifecycle test reads the YAML project config — 2026-12-22 CET

Fix during the first TRA deployment (user direction 2026-12-22: "fix stuff
along the way, the architecture is set"). The first "Deploy Assistant Team"
run installed the team, but its functional test failed in
`app/routing/validate_projects.py`: it read the default project config with
`json.loads`. Since 2.10.0 `team create-project` writes that file as YAML, so
the read failed with "Expecting value: line 1 column 1". Confirmed cause: the
same test's version 1 check, which ran first, had asserted the YAML default.
Change: read the file with `yaml.safe_load` (PyYAML is already required by
`environment-config.py`). Only the test changes; the product is unchanged.
Agent choice: `yaml.safe_load` in the test instead of importing the product's
`read_config`, to keep the test small. Commit: a28bcb2.

## 2.12.0: install onto a marked TRA VM with a cold resize; CCNG MCP entries — 2026-12-22 CET

Implements the user decisions of 2026-12-22 (in chat; entry below and the
TRA entries): deploying the use case creates only AAP objects; "Deploy
Assistant Team" installs onto a chosen, newly deployed TRA VM that carries the
AutoDeploy marker `vm_assistant_team_allowed`; the team writes its MCP
connection for CCNG's Codex and Claude on that TRA. The old inventory
"Assistant Team", its host and the old VM are kept for now (their retirement
is a separate later user decision); no job template uses them.

Changes:
- `playbooks/deploy.yml`: survey input `tra_vm_name` (inventory
  "AutoDeploy"). First play (localhost) requires a name `tra-<flavour>-vNN`
  that exists in the inventory, has the marker and a `disk_size`. Second play
  runs the new `tasks/tra.yml`: target = TRA size from its inventory entry
  `vm` + `assistant_team_vm_size` (one block in `vars/main.yml`: 4 vCPUs,
  12800 MiB, 40G; a dev/aiops TRA becomes 6, 20992, 60G); when the entry
  differs from the target it stops `command-center-ng.service` (system unit,
  `User=ccng`, from command-center-ng `ansible/deploy_command_center.yml`)
  with `systemd_service`, launches "Resize VM (cold)" with the certified
  `ansible.controller.job_launch` (pattern of the TRA use case's
  `launch-job.yml`, credential "AutoDeploy - AAP API") and waits for success,
  waits for SSH and starts CCNG again (`state: started`). Then the role and
  the functional test as before, on the TRA host.
- `functional-test.yml`: targets `tra_vm_name`, with the same existence check.
- New `tasks/ccng.yml` (only with an MCP token): certificate as system trust
  anchor `/etc/pki/ca-trust/source/anchors/assistant-team-mcp.crt` with an
  `update-ca-trust extract` handler; Codex block with its own marker
  `# {mark} assistant-team MCP` in `~ccng/ccng-wd/codex/config.toml`; Claude
  `claude mcp add-json --scope user assistant_team` as `ccng` with `HOME` and
  `CLAUDE_CONFIG_DIR`, only when missing or different (reads `.claude.json`
  first). Secret tasks use the `assistant_team_no_log` switch. CCNG account
  and paths are role defaults `assistant_team_ccng_*` (values of the TRA
  use case's `tra-common.yml`).
- `collections/requirements.yml`: `ansible.controller` 4.8.11 (same pin as
  AutoDeploy Base).
- README (Deploy, Configuration, MCP, Functional test, gaps), README.TLDR.md.
- Private companion 0.10.0: stage `usecase-infra/` → `aap-content/`, workflow
  removed, job templates on inventory "AutoDeploy" with survey `tra_vm_name`
  and the former group settings as extra variables (private commit
  `01fcf40`).

Agent choices:
- The first run stores its size target in `/etc/assistant-team-vm-size.json`
  on the VM, and later runs reuse it. Reason: "Resize VM (cold)" records the
  grown size in the inventory entry, so "entry + team size" would grow the VM
  again on every rerun. Alternatives: a copy of the TRA flavour sizes in this
  project (duplicated data), or always launching the resize (grows again).
- CCNG is stopped and the resize launched only when the inventory entry
  differs from the target, so a rerun does not stop CCNG. CCNG is started
  again in an `always` right after the resize (also after a failed resize),
  before the installation, not after the test; the boot after a resize
  already starts an enabled CCNG at that point. A TRA without the CCNG unit
  is not stopped or started.
- A localhost check play in `deploy.yml` and `functional-test.yml`: an
  unknown `tra_vm_name` would otherwise skip all plays and report success.
- The former group variables (`assistant_team_user`, Vertex settings,
  `assistant_team_gcloud`) move to job template extra variables, as the TRA
  use case keeps its plain settings in job templates.
- A different Claude entry is removed and added again (`add-json` refuses an
  existing name), as the TRA use case does.

Verification: YAML parse, Ansible syntax check (stub of
`ansible.controller.job_launch`), a local localhost check of the size and
Claude comparison expressions. Not verified: no AAP run, no resize, no CCNG
stop/start, no Codex/Claude connection to the server.
Implementation commit: `ff2afca`.

## Use case deployment creates AAP objects only — 2026-12-22 CET

User decision (2026-12-22, in chat): deploying the assistant-team use case
with the AutoDeploy deployer creates only the AAP objects; it no longer starts
the installation. The installation ("Deploy Assistant Team") is started
separately with a chosen TRA VM, because it stops and resizes that VM.
Finding (AutoDeploy source): the deployer launches the template "Deploy
External Prerequirements: <label>" only for the stage `usecase-infra`; the
stage `aap-content` applies objects only (as the TRA use case does). Plan: the
private stage moves to `aap-content/` and the workflow is removed. Not yet
implemented.

## 2.11.0: UBI 9 images with Red Hat development tools; image revision — 2026-12-22 CET

Implements the user decisions of 2026-12-22 (entries below): the four harness
images are built on UBI 9 at deployment time on the target host
(`redhat.rhel_system_roles.podman_image`, rootless store of the runtime
account), with `ansible-core`, `ansible-lint` and `yamllint` from
`ansible-automation-platform-2.7-for-rhel-9-x86_64-rpms` and `ripgrep` from
EPEL 9; the per-role containers stay; the tag gets an image revision.

Changes:
- `Containerfile.node` / `Containerfile.vibe`: `dnf` instead of `apt`;
  Node.js from the `nodejs:22` module stream, Vibe on `python3.12`
  (AppStream); `git-core`, `tmux`, `python3`, `procps-ng`, the development
  tools (`--enablerepo` for the disabled AAP repository), `epel-release` then
  `ripgrep`; user `agent` UID/GID 1000, `HOME=/home/agent`, `/workspace` as
  before.
- Image tag `<CLI version>-<revision>`: `IMAGE_REVISION = 'r1'` and
  `image_name()` in `app/routing/connector-team.py`, matching
  `assistant_team_image_revision: r1` in the role's `vars/main.yml` (build,
  version check, CLI export). Stopped role containers with another image
  are recreated on the next start.
- Login profiles: Codex and Gemini run with the host's `/usr/bin/node`
  (`@nodejs:22/common`, host task); the `bin/node` export and hard link are
  removed. Vibe is installed with `ansible.builtin.pip` into a Python 3.12
  venv in the profile's `.install/`; the portable Python download and overlay
  are removed. The connector writes Vibe's configuration with
  `/usr/bin/python3.12` (was the profile's portable Python). `python3.12`
  and `python3.12-pip` moved from `mcp.yml` to `host.yml`.
- Base: `registry.access.redhat.com/ubi9/ubi:9.9@sha256:a4b526ded4838f37fb5a3dc14ff242e61444b765ca261caf7ce8a40061f476d5`
  (multi-architecture manifest list; digest fetched anonymously from the
  registry v2 API and checked against the downloaded list on 2026-12-22).

Agent choices:
- The standard `ubi9/ubi` image (full `dnf` with module streams), not
  `ubi-minimal`; one base for all four images.
- Vibe on the host in a pip venv instead of a copy out of the image: pip in
  the image installs into `/usr/local/lib` and `/usr/local/lib64`, which the
  host Python would only find with `PYTHONPATH` for both. Tradeoff: the host
  copy is resolved by pip separately from the image (same pinned Vibe
  version, transitive versions may differ).
- In the Vibe image, pip installs Vibe as root into `/usr/local`; the
  connector hooks keep running with `python3` (RHEL 9's 3.9, which they
  support; Debian had 3.11/3.12).
- `npm install -g --prefix /usr/local`: the global prefix of RHEL's npm was
  not verified, so the export path is explicit.
- `epel-release` from the Fedora `epel-release-latest-9` URL (not
  version-pinned); `ripgrep` itself is checked with the EPEL signing key.
- `--setopt=install_weak_deps=False --nodocs` (as `--no-install-recommends`
  before); development tools in all four images; only `ansible-core`,
  `ansible-lint` and `yamllint`, not the `ansible-dev-tools` bundle.
- Old image tags are not removed automatically (documented manual
  `podman image prune -a`); existing profile copies are kept (`creates`),
  so an old installation needs its profiles' `.install/` removed for a clean
  state (the TRA target is fresh).

Verification: Python compile, YAML parse, Ansible syntax check (stub
collection). Not verified: no image built (subscription access of the
rootless build, `dnf` resolution, EPEL, npm prefix, CLI starts on UBI), no
host Vibe venv, not deployed.
Implementation commit: `9d6b6b1`.

## Keep the containers; rebuild them on UBI with Red Hat development tools — 2026-12-22 CET

User decisions (2026-12-22, in chat):
- Workers get development tools from Red Hat RPMs (the user pointed out that
  they exist): `ansible-core` and `ansible-dev-tools` (`ansible-lint`
  26.10.1, `yamllint` 1.38.0) from `ansible-automation-platform-2.7-for-rhel-9-x86_64-rpms`
  (Ad hoc job 228, read-only query on the VM).
- The worker images move from Debian (`node:22-bookworm-slim`,
  `python:3.12-slim-bookworm`, chosen "for present acceptance" on 2026-11-05)
  to UBI, so that the RPMs install in them. This resumes the deferred UBI item
  of `TODO.md`.
- The images keep being built at deployment time on the target host; the tag
  gets an image revision so that every image change rebuilds once.
- The per-role containers stay. The user asked whether they are needed and
  whether dropping them saves memory. Measured with `devteam1` running (Ad
  hoc job 231): container overhead about 57 MiB for 8 roles (`conmon`,
  `slirp4netns`); the CLIs use the memory (Codex about 300 MiB each after
  start). The containers are the separation between roles in automatic
  approval mode.
Base (user decision 2026-12-22): UBI 9 for now (not UBI 10).
Not implemented yet; open technical checks: `ripgrep` (not in RHEL), the
login-profile CLI export from the images, subscription access in the rootless
build.

## 2.10.0: YAML project config and a marked team leader — 2026-12-22 CET

User decisions (2026-12-22, in chat), replacing the 2.3.0 rule "the first role
is the lead":
- A role leads only when it is marked; the marker is `teamleader: true`. At
  most one team leader, a visible worker. Without a mark the team has no
  leader (as the user expected for `devteam1`); the role instructions then say
  that the operator addresses roles directly and the roles agree on work among
  themselves. Alternatives: no lead at all; keep the first role.
- The project config is YAML for readability (asked by the user); the role
  key is `agent_profile` (the user first proposed `agent`, then `profile`,
  then decided `agent_profile`).
Agent choices: existing JSON configs and the key `profile` are still read
(JSON is valid YAML), so running projects such as `devteam1` keep working;
the file name stays `project.<name>.config`; version 1 configs have no team
leader; the default team of `team create-project` names and marks its role
`teamleader` (starter prompt `app/prompts/teamleader.md`, was `lead.md`);
duplicate keys are refused with a YAML loader check. The host installs
`python3-pyyaml` (Red Hat repositories). The functional test now checks the
YAML default config, the duplicate-key error, a marked leader and a team
without leader. Verification: Python compile, local parser checks, Ansible
syntax check; not deployed.

## 2.9.0: MCP on the internal network too; ansible.mcp smoke test — 2026-12-22 CET

User decisions (2026-12-22, in chat): the smoke test after the MCP deployment
uses `ansible.mcp` from AAP (the hub entry stays), and the server listens on
the internal network as well as on localhost, so AAP can reach it without a
tunnel (alternatives: SSH tunnel, on-host script). Changes: the unit listens
on all addresses; the `ansible.mcp` plays of 2.7.1 return to the functional
test; `app/mcp/check-mcp.py` is removed; `ansible.mcp`/`ansible.utils` return
to `collections/requirements.yml`. Private 0.9.0: new certificate (SAN
`127.0.0.1`, `localhost` and the fixed addresses of the TRA flavours) and the
`SSL_CERT_FILE` injector again. Agent choice: the certificate names the
addresses of all TRA flavours, so any of them can host assistant-team.
Not deployed.

## 2.8.0: MCP server on localhost, check on the host — 2026-12-22 CET

Implements the approved plan for assistant-team part (4): the MCP server
listens on 127.0.0.1 (systemd unit); `app/mcp/check-mcp.py` checks it on the
host with the official MCP client (HTTPS, certificate as trust anchor, token;
401 without token, tools, status and last 5 messages of each running project,
send refusal), called from the functional test. The `ansible.mcp` plays and
its project requirement are removed; the private repository replaces the
certificate (SAN `127.0.0.1`, `localhost`) and drops the `SSL_CERT_FILE`
injector (private 0.8.0). Not deployed; the TRA target follows after the
AutoDeploy cold resize job. Open: `ansible.mcp`/`ansible.utils` stay in the
AutoDeploy Base hub list without a consumer (user to decide keep or remove).

## Direction: run assistant-team on a TRA VM, resized live — 2026-12-22 CET

User decision (2026-12-22, in chat; proposed by the user): move assistant-team
from its own VM onto a TRA VM (own Linux user `ac-agents`, MCP server on
localhost). TRA VMs keep their normal size; installing assistant-team on a TRA
first grows the VM. The user asked whether this works without downtime and
decided: "if we can do this online, we should".

Findings (RHEL 9 "Configuring and managing virtualization", source review, no
live test): a running KVM guest can grow up to limits set at definition time:
vCPUs up to `maxvcpus` (`virsh setvcpus --live`), memory up to `maxMemory`
with a `virtio-mem` device (RHEL 9.4+ host and guest, memory onlining in the
guest) or up to a balloon ceiling, disk at any time (`virsh blockresize`, then
grow the file system). AutoDeploy's `rhel_vm` role defines fixed `vcpus` and
`memory` today; `community.libvirt.virt_install` 2.4.0 offers `maxvcpus` and
`maxMemory`/`currentMemory` options, but no `virtio-mem` device option. The
existing TRA-dev VM needs one restart or rebuild to get the headroom.
Follow-up user decisions (2026-12-22): only newly deployed TRA VMs get the
headroom; existing TRA VMs are not restarted or changed. Moving `devteam1` is
not necessary.
Headroom (user decision 2026-12-22): the maximum is the sum of the TRA size
and the assistant-team size, from the AutoDeploy CaC: 2 + 4 vCPU = 6 vCPU,
8192 + 12800 MiB = 20992 MiB; the disk grows by 40G (20G to 60G) on install.
Transport (user decision 2026-12-22): no plain HTTP, also not on localhost.
Resize method (user decision 2026-12-22, supersedes the live-resize direction
above): cold resize. Installing assistant-team on a TRA VM stops CCNG, shuts
the VM down, raises vCPU, memory and disk to the sum above, starts it and then
installs. No headroom at VM definition is needed. The resize belongs to
AutoDeploy and must run from AAP, not from a session on the TRA VM. Agent
proposal: check the hypervisor's free memory before the resize.
Further user decisions (2026-12-22): assistant-team goes only onto newly
deployed TRA VMs, also with the cold resize; the MCP server on the TRA host
uses HTTPS on localhost with the token and a self-signed certificate (stdio
through a sudo rule was proposed and not chosen).
Functional test (user decision 2026-12-22): the MCP check runs on the TRA host
itself, because `ansible.mcp` runs on the AAP side and cannot reach localhost.
Plan approved by the user (2026-12-22, structured question): AutoDeploy marks
new TRA VMs and adds a "Resize VM (cold)" job (free-memory check, clean
shutdown, 6 vCPU / 20992 MiB / +40G, start, grow file system, size recorded in
CaC); assistant-team targets a marked TRA VM with the cold resize first; MCP
on 127.0.0.1:8443 with a new self-signed certificate (127.0.0.1, localhost)
and the existing token; an on-host check script with the official MCP client
(agent choice: `ansible.mcp` cannot run there); CCNG side: certificate trust
and MCP entry. Retiring the team VM is excluded and needs its own approval.
Live jobs get a go/no-go from the user before they run.
Follow-up (user decision 2026-12-22): an existing TRA VM is taken as it is;
the TRA deployment must not compare its saved profile size with the VM entry
(after a cold resize they differ). The TRA use case moved from AutoDeploy
(2.0.0, `1863aef`, another session) to `kvegh/ai-dev-environment`; the
decision must be applied there.
CCNG client side (user decision 2026-12-22): the assistant-team deployment
writes the MCP entry for the CCNG workers and the certificate trust on the
TRA host (one token source). Finding: the TRA deployment (Setup, now moving to
`ai-dev-environment`) regenerates the Codex `config.toml`, the project
`.mcp.json` and the Claude settings and checks their previous hashes, so a
second writer would conflict with it. User decision (2026-12-22): the TRA
deployment must not compare file hashes; it must check whether its own
relevant entries are present and converge them, and leave other entries
alone. Then assistant-team can add its own entry. The change belongs to
`ai-dev-environment` and waits for the finished TRA move.

Expected effects (not yet implemented): no separate VM (frees 12.8 GiB on
`ahvb`); MCP on localhost removes the certificate, the credential fields and
the network test of 2.7.x; the functional test must run where the server is
reachable. Concerns kept: a team that uses too much memory can affect CCNG on
the same host; the resize belongs to AutoDeploy (VM ownership).

## 2.7.1: MCP functional test with ansible.mcp; secrets created — 2026-12-22 CET

User decisions (2026-12-22, in chat):
- The agent creates the token and the certificate and stores them in the
  Vault CaC. The user selected the Vault password file on the workstation
  (outside Git); vault ID `cac`.
- The functional test uses the `ansible.mcp` modules, not `uri` calls, and
  reads the real running projects (status and last 5 messages each) instead
  of a disposable test team ("too expensive").
- `ansible.mcp` and `ansible.utils` go into the v49 hub through the AutoDeploy
  CaC, certified first (AutoDeploy private 1.57.0, `f87906d`).

Finding: the Codex binary uses rustls/webpki (`CaUsedAsEndEntity`), which
rejects a server certificate marked `CA:TRUE`. The certificate is therefore
self-signed with `CA:FALSE`, `serverAuth` and the VM address as IP SAN (keeps
the user's self-signed decision; an own CA was proposed and withdrawn).
Acceptance by Codex is unverified until the CCNG registration.

Agent choices: EC P-256 key, 5 years validity; `SSL_CERT_FILE` injected by the
credential, because `ansible.mcp` has no CA-file option (the AAP host trust
store stays unchanged); the HTTP 401 check is dropped (needs `uri`).

## 2.7.0: MCP server for CCNG implemented in source — 2026-12-22 CET

Implementation commit: `8d3bcb9`.

User direction (2026-12-22, in chat): start the implementation. Source 2.7.0
adds `app/mcp/team-mcp-server.py` and its installation (`tasks/mcp.yml`, a
systemd user unit, Python 3.12 from AppStream, MCP SDK `mcp==2.4.0` from PyPI
in its own environment) and a network check in the functional test. Not
deployed: the token and the certificate do not exist yet; how to create and
store them without a Vault password on the workstation is an open question.

Findings: the upstream broker accepts `tell` from any sender name and wakes an
idle recipient for urgent messages, so `send_message` needs no broker change.
The role gateway lets roles send only to other roles, so roles cannot answer
`ccng` directly. The VM has no firewalld (Ad hoc job 221 — read-only check,
2026-12-22), so no port is opened. The SDK 2.x shows the text only of
`ToolError` exceptions to clients.

Agent choices (not user decisions; the user can change them):
- sender name `ccng`; `send_message` goes to one visible role and wakes it;
- port 8443; listen on all addresses; stateless streamable HTTP with JSON
  responses (one POST per tool call);
- a small bearer-token check in front of the app instead of the SDK's OAuth
  token verifier (no authorization server in this demo);
- only the direct dependency is pinned until a lock file can be written from
  the first installation (no pip or Python 3.11+ on the workstation);
- the server is installed only when the token is set.

## MCP server certificate: self-signed — 2026-12-22 CET

User decision (2026-12-22, in chat): the MCP server uses a self-signed server
certificate. Client nodes (CCNG) trust this certificate directly as an anchor,
in the same way as TRA-dev trusts `aap-mcp.crt` and `autodeploy-mcp.crt` now.
Alternatives: the AutoDeploy internal CA (one anchor, but its key is in
AutoDeploy's private CaC, which separate repositories cannot read), or a new
dedicated CA (more maintenance for one server). The key and certificate go
Vault-encrypted into `assistant-team-secrets` when the server is implemented.
Documentation only; the implementation (2.7.0) has not started.

## MCP server for CCNG: decisions — 2026-12-22 CET

User decisions (2026-12-22, in chat):
1. The CCNG local-only rule needs no exception; it was reviewed and simplified
   (Setup 0.14.3: remote agent monitoring is not planned). A CCNG worker that
   calls tools on this MCP server does not manage remote sessions.
2. Use the official MCP Python SDK; take it from Red Hat repositories "if you
   can". Finding: the RHEL 9 repositories do not provide it (`dnf` search), so
   it comes from PyPI with pinned versions in its own environment.
3. Read and write: CCNG also sends messages to the team.
4. No plain HTTP: HTTPS only, with a generated certificate that the client nodes
   trust. Finding: AutoDeploy already has an internal CA (certificate in the
   private inventory, key Vault-encrypted); TRA-dev currently trusts the AAP and
   AutoDeploy MCP certificates. Which CA signs the server certificate is open.
Direction from earlier in the discussion: direct connection on the internal
network (not through AAP), token login, read tools first, then an `ask` tool
to an information role. Implementation waits for a handover (user request).

## Record the current state and open decisions in the README — 2026-12-22 CET

The README "Current state" still described 2.4.0 as not deployed, and the open
decisions existed only in Beads and chat. The README now shows the deployed and
verified 2.6.0 state, a short version history, and a table of open decisions
and next steps (MCP server for CCNG, development tools, Git worktrees, Vault
files in the workspace, lead rule, shared logins, small known issues). The
TLDR is aligned. Documentation only.

Discussed 2026-12-22 (not yet decided): an MCP server on the assistant-team VM
for CCNG, combining read tools (messages, summary, status) with a later `ask`
tool to an information role; direct connection over the internal network, not
through AAP (user preference). The CCNG local-only rule was simplified in the
Setup repository (0.14.3): remote agent monitoring is not planned.

## 2.6.0 deployed and verified on v49 — 2026-12-21 CET

Job 214 — Deploy Assistant Team (revision `07f8917`) succeeded 22:15–22:25 CET,
`failed=0`; the new `connector-team.py` was in place at 22:18:51 CET. Lifecycle
and real-CLI idle tests passed (Claude, Gemini, Codex, Mistral). Still open:
`team destroy` fails in the idle test cleanup (fallback removal works);
`build-info.json` records commit `unknown` (the AAP project checkout has no Git
metadata). Documentation receipt within 2.6.0.

## Timestamps in the watch header (2.6.0) — 2026-12-21 CET

User decision: the colored watch header and closing line also show the time.
The broker stores `created_at` as UTC ISO 8601 with nanoseconds; the watch
shows it in Austrian time with the CET/CEST label (the VM clock runs in US
Eastern time), with the date only for messages not from today. Agent choices:
Europe/Vienna as display zone (workspace timestamp rule); a live event without
a stored time shows its receipt time; fraction digits are normalized to six
for Python 3.9.

## 2.5.2 deployed and verified on v49 — 2026-12-21 CET

Job 210 — Deploy Assistant Team (revision `5a6cb9a`) succeeded 21:55–22:04 CET,
`failed=0`. The lifecycle test (including the new watch block) and the real-CLI
idle test (Claude, Gemini, Codex, Mistral) passed. Still open: `team destroy`
fails in the idle test cleanup (fallback removal works). Documentation receipt
within 2.5.2.

## Fix the buffered watch read in the lifecycle test (2.5.2) — 2026-12-21 CET

Job 207 — Deploy Assistant Team (2.5.1, `ee6a252`) failed again in the
lifecycle test: the block held only the header line. Cause (confirmed by a
local simulation): `select()` checks the OS pipe, but the first `readline()`
already moved the whole message into Python's buffer, so `select()` timed out
although the lines were there. The same cause explains the 2.5.0 failure.
Fix: wait with `select()` for the first line only, read the rest directly,
bounded by a 10 s alarm.

## Fix the watch block test (2.5.1) — 2026-12-21 CET

Job 204 — Deploy Assistant Team (2.5.0, `5c7a3a8`) installed the software, but
the lifecycle test failed at `validate_projects.py:140`: after the header line
(`builder -> reviewer`, passed), the next line did not hold the message text.
The 2.5.0 test assumed the text is exactly one line after the header. Fix: read
the whole block up to the closing line and look for the text inside it. The
watch format is unchanged.

## Watch header and closing line (2.5.0) — 2026-12-21 CET

User decision: `team watch` must always show who talks to whom. The user chose
option 2 ("Header at the start and at the end of each message ... coloured
vividly"): each message is a header line `━━ [id] sender -> receiver ━━`, the
plain text, and a closing line `── end of [id] sender -> receiver ──`; with a
color terminal both lines are bold on the sender's color. Options considered:
a prefix on every line, a colored left bar. `-N` still counts messages, not
lines (user accepted). validate_projects.py reads the new three-line layout.

## 2.4.1 deployed; devteam1 stop/start verified — 2026-12-21 CET

Job 200 — Deploy Assistant Team (revision `767f4f7`) succeeded 21:15–21:24 CET,
`failed=0`; lifecycle and real-CLI idle tests passed for Claude, Gemini, Codex
and Mistral. At the user's request the coordinator stopped and started
devteam1 (ad hoc command 203, 21:23–21:25 CET): `team stop` succeeded (rc 0),
and after 60 s all 8 roles showed `native: running`. Still open: `team destroy`
fails in the idle test cleanup (fallback removal works); containers ignore
SIGTERM. Documentation receipt within 2.4.1.

## Codex stop refused with the automatic reviewer (2.4.1) — 2026-12-21 CET

`team stop devteam1` failed: "Multiple active native main conversations were
detected" for architect (Codex). Evidence (read-only, ad hoc command 199): the
Codex process held two thread-writer locks, the main conversation (`cli`,
`user`) and an ID that is not in `state_5.sqlite`, most likely the ephemeral
thread of the `auto_review` approvals reviewer added in 2.4.0. The filter only
removed known non-main threads. Fix: with more than one lock, keep only the
confirmed main conversations. Also observed: before 2.4.0 this Codex had
spawned its own sub-agents named coder, security and architect2, which
explains the earlier memory growth; `features.multi_agent=false` prevents it.

## 2.4.0 deployed and verified on v49 — 2026-12-21 CET

Job 194 — Deploy Assistant Team (revision `8e20f4a`) succeeded 21:02–21:11 CET,
`ok=105 changed=8 failed=0`. The lifecycle test passed. The new real-CLI idle
test passed for Claude (claude-work), Gemini (gemini-work), Codex (codex-work)
and Mistral (mistral-priv): all native sessions still ran after 150 s without
a prompt. The user restarted devteam1 at 21:11 CET; its containers have the
new limits (Codex 3072 MiB, others 1200 MiB) and a UTF-8 locale.
Known small issues: `team destroy` failed for the idle test project (the
script's fallback removed its containers and files; cause not yet known);
containers ignore SIGTERM, so stops wait 10 s before SIGKILL. Model access is
still verified only through the user's own team runs. Documentation receipt
within 2.4.0.

## Runtime fixes and automatic approval (2.4.0) — 2026-12-21 20:55 CET

Implementation commit: `1d53a03`. Deployment and live test: see the next entries. Evidence came from team devteam1 on v49 (2026-12-21 ~20:35 CET).

- **Container memory** (user decisions 2026-12-21 CET): first "raise the
  container memory usage to 1200MB" for all roles. Codex was then OOM-killed
  again at 1200m while working (anon RSS ~1.2 GB, sub-agents active), and the
  user decided "set codex for 3G each"; the other roles keep 1200m. Codex
  0.160.1 was first killed at 768m (anon RSS ~770 MB); Claude roles used
  ~70–230 MB. `CONTAINER_MEMORY_MIB` in `connector-team.py`. Before this
  deployment the 1200m limit was applied by hand to the running devteam1
  containers (`podman update`) as a temporary workaround.
- **No Codex sub-agents** (user decision 2026-12-21 CET, "Tell them not to
  use sub agents"): `-c features.multi_agent=false`, the key of the collab
  tools, stable and on by default in 0.160.1 (`codex-rs/features/src/lib.rs`).
- **Codex automatic reviewer may approve escalations** (user decision
  2026-12-21 CET, "Decision 2: A, allow"): `approvals_reviewer="auto_review"`
  may approve commands outside the workspace-write sandbox, including network
  access (for example `git clone`), without a human.
  Agent choice: a stopped container created with other limits (or without
  `LANG`) is recreated on the next start; a running one is kept until the
  project restarts. Homes and workspaces are bind mounts, so no data is lost.
- **Codex plugins off** (agent choice, within the coordinator's task to
  disable the start-up download if a documented setting exists). The Codex
  0.160.1 source (`codex-rs/core-plugins/src/startup_sync.rs`, `manager.rs`)
  syncs the curated marketplace `github.com/openai/plugins` (~120 MB; git,
  then an in-memory HTTP zipball, then an export archive) and remote plugin
  bundles at start, all gated by `features.plugins` (documented in the Codex
  config reference). That this sync caused the ~500 MB traffic and the
  memory peak is an inference from the source, not a live measurement.
  Passed as `-c features.plugins=false` to the TUI and the hook-setup app
  server instead of `config.toml`, because `config.toml` is written only
  once and existing role homes would not get it.
- **Gemini resume only with a turn** (coordinator task; implementation
  details are agent choices). Gemini CLI 0.63 writes a metadata-only session
  file at start, and `--resume` accepts only sessions with resumable content
  (`packages/cli/src/utils/sessionUtils.ts`, `chatRecordingService.ts`).
  `native-sessions.py` accepted the metadata, so a restart without turns ran
  `gemini --resume <id>` and the pane exited with status 42. Now the session
  file is replayed like Gemini does (messages, rewinds, checkpoints) and only
  sessions with a resumable user or model message count. A saved pointer to
  an existing empty session becomes pending, so the role starts fresh
  instead of failing. Claude already requires a user/assistant entry; Codex
  creates its rollout only at the first turn, so the same risk there is
  lower (not live verified).
- **Relaunch once after a clean exit** (coordinator task; agent choice of
  the mechanism). Claude Code printed "Restarting Claude Code to apply the
  new model…" and the pane died with status 0. The pane command is now a
  small `sh -c` wrapper: on status 0 it asks `native-sessions.py resume-args`
  for the current resume arguments and starts the CLI once more. Non-zero
  status, signals and a second exit stay visible. Tradeoff: a deliberate
  `/exit` is also relaunched once. Why Claude 2.1.292 exits with 0 there is
  not confirmed (the 2.1.316 binary relaunches a child and exits with the
  child's status).
- **Automatic approval for all workers** (user decision 2026-12-21 CET; the
  per-tool modes are agent choices from the pinned versions' docs and
  source): Claude `--permission-mode auto` (classifier review); Codex keeps
  `--sandbox workspace-write --ask-for-approval on-request` and adds
  `approvals_reviewer="auto_review"` (reviewer subagent); Gemini
  `--approval-mode=yolo` (no reviewer mode in 0.63; the optional Conseca
  checker is not enabled); Mistral Vibe `--auto-approve` (its
  `--smart-approve` still asks a human for risky calls, which blocks an
  unattended pane); Antigravity 1.3.1 unchanged (`--mode=auto` needs 1.3.5+,
  and skip-permissions would disable its own sandbox). Open user decision:
  the Codex reviewer can approve escalations, including network access for
  a command; a deny rule or granular policy would block that.
- **`team status` native state and compact old roles** (coordinator task):
  one shared function reads the pane state for attach and status; removed
  roles without a running container are listed on one line.
- **UTF-8** (coordinator task): `LANG=C.UTF-8` in every container (built into
  the Debian bookworm glibc of all images); `team attach` uses `tmux -u`.
- **Idle test of the real CLIs** (coordinator task; agent choice: a separate
  script `validate_native_idle.py` instead of extending the dummy-harness
  test). One role per vendor with saved credentials, launched through
  `team`, no prompt, alive after 150 s; about 3 minutes; skippable with
  `assistant_team_test_native_idle=false`.

## Do not lock the runtime account password (2.3.2) — 2026-12-21 CET

User decision: the deployment must not lock the `ac-agents` password. Before,
`password_lock: true` re-locked it on every run, so a password set by hand was
locked again (Jobs 169 and 172). Now the user module only creates the account;
a new account still has no password until the operator sets one, and reruns
keep a password set by hand. Tradeoff explained to the user: a hand-set
password is not in the repositories, so a VM rebuild loses it; `sudo -iu` and
SSH key login were offered as alternatives.

## 2.3.1 verified on v49 — 2026-12-21 CET

Job 172 — Deploy Assistant Team (revision `9d7d022`) succeeded 17:27–17:33 CET,
`ok=103 changed=7 failed=0`. The extended functional test passed: version 1
config and config error message, default team, custom roster with a hidden
worker, reader isolation, stop/restart isolation (dummy harnesses, no model
calls). Model access remains unverified. Documentation receipt within 2.3.1.

## Fix a crash in team create-project (2.3.1) — 2026-12-21 CET

The first v49 run of 2.3.0 (Job 169 — Deploy Assistant Team, from Job 165 —
Deploy defined UseCases to AAP) installed the software, but the functional
test failed: `team create-project` crashed with UnboundLocalError, because
`initialize()` in `connector-team.py` calls the module function `settings()`
and also assigned a local variable `settings`. 2.3.0 is implementation
commit `8170cbc`. Fix: rename the local variable to `settings_file`. A scan of
all application files found no other shadowed module function in use.

Open decision (user, 2026-12-21): the lead rule. 2.3.0 makes the first role the
lead; the user said devteam1 defines no lead. Options under discussion: no
lead, lead only when marked, first role leads.

## Flexible roles implemented (2.3.0) — 2026-12-21 17:11 CET

User decisions (2026-12-21 CET, relayed by the coordinator): project config
version 2 with `roles` as an ordered map role → profile; the first role is the
lead (replaces `orchestrator`); `summarizer` and `observer` are reserved,
optional hidden report roles with a Claude profile; all other roles are visible
workers, `{"profile", "visible": false}` makes a hidden worker; 1–12 roles;
role names are lowercase DNS labels; prompts stay `# Role:`/`[Role:]` sections
in `assistant-prompt.md`; changes only while stopped; default team lead
(claude-work), builder (codex-work), reviewer (gemini-work), summarizer,
observer; version 1 files keep working with orchestrator as lead; errors name
the file; connector roles lose their special `--tools ''` start; colors from a
palette by role order; roster text generated from the roles. Logins: analysis
and proposal only in this pass (`seed_auth` unchanged).

Summary of changes: `environment-config.py` reads and validates both versions
(path in every error, duplicate keys refused) and writes the default team;
`connector-team.py`, `project-team.py`, `passive-readers.py`,
`project-identity.py`, `project-rename.py` and `unarchive-project.py` use the
project's roles; the application writes each role's `profile.json` itself; the
deployment no longer renders a roster and removes `agent-connector/profiles/`;
the prompt template is seeded from all files in `app/prompts/` (new `lead.md`,
`reviewer.md`; connector starters removed); `validate_projects.py` covers the
default team, a custom roster with a hidden worker, a version 1 config and a
config error message. Implementation commit: `8170cbc`.

Agent choices (no explicit user decision):
- The application generates role profile directories from the project config
  instead of the deployment roster: `profile.json` is fully derivable from the
  config, so the roster in the private CaC is no longer needed
  (`assistant_team_roles` becomes unused; removing it there is a CaC change).
- Role names at most 19 characters: the longest former role name, so the
  existing project-name socket-path check in `project-names.py` stays valid.
- The lead must be a visible worker; names that differ only by hyphens are
  refused (prompt headers ignore hyphens).
- A disabled default profile falls back to the same vendor's other enabled
  profile; without one the disabled default is written and `team start` names
  it (no `null` placeholders in version 2).
- Version 1 connector roles: the helper first read them as hidden workers
  with tools; the coordinator changed this (Agent choice, review): they are
  skipped and their prompt sections ignored, because starting former no-tool
  placeholders as normal workers would add capabilities nobody asked for.
- Stop, status and cleanup use the roles that have a profile directory, so
  containers of roles removed from the config are still stopped; their files
  are kept. Start refuses while a changed or removed role still runs; broker
  registrations of roles that are no longer visible are removed at broker
  start.
- Codex hook trust and Mistral readiness apply to every visible role of that
  vendor; hidden workers have no connector hooks. The unused builder-only
  Codex repair functions were removed (dead code).
- The prompt check runs in `preflight`, after the authentication check.
- The deployment removes the former `agent-connector/profiles/` directory
  (generated role definitions only).

Validation: Python compile; local pure-Python checks (config validation incl.
error cases, version 1, prompts, roster, colors, identity rebase); Ansible
syntax check with the local stub. Not deployed; `validate_projects.py` not run.

## Flexible roles and worker count — design direction — 2026-12-21 CET

User decisions: teams need flexible roles and a flexible number of workers;
a role is name, profile, prompt and visible/hidden; up to 12 workers; the same
login may serve several workers. Proposals approved by the user: one lead flag
per team (instead of the fixed orchestrator), changes only while a team is
stopped, connector roles become normal optional roles. Rejected for now: mapping
devteam1 onto the eight fixed roles.

Finding: workers get a copy of the profile login (`seed_auth`); for rotating
account logins (Codex) copies in concurrent use invalidate each other, so the
design uses one shared login directory per profile (to verify per tool).
Design: `docs/flexible-roles-design.md` (not implemented, target 2.3.0).
Version 2.2.2 is documentation only.

## Idempotency check on v49 — 2026-12-21 CET

Job 120 — Deploy Assistant Team (2.2.1, project revision `285ee35`) succeeded
08:35–08:42 CET with `changed=4`: three changes from the certified selinux
role's module load (temporary files), one from the version files (expected
for 2.2.0 → 2.2.1). Agent choice: accept the role behaviour instead of a
workaround around certified content. Recorded within 2.2.1 (documentation
receipt, no version increment, as earlier receipts in this history).

## Verified deployment on v49; remove the last receipt task — 2026-12-21 CET

Deployment of 2.2.0 (project revision `acdb843`) with private 0.6.0 succeeded
on v49: Job 113 — Deploy defined UseCases to AAP (08:18–08:32 CET), Workflow
job 117 — Deploy External Prerequirements: assistant_team and Job 118 — Deploy
Assistant Team (08:21–08:32 CET, failed=0). The functional test passed. Model
access remains unverified (no model calls); codex-work and mistral-work have
no saved login.

Job 118 skipped "Record successful functional checks for this tracked
deployment only", a leftover of the removed receipt code. Agent choice
(dead-code removal, routine): delete it in patch 2.2.1. Validation: syntax
check with the local stub. Not yet run on AAP; idempotency rerun pending.

## Install onto the existing AutoDeploy VM — 2026-12-21 CET

User decisions (2026-12-20/21 CET, assistant-team chat):
- Deploy on a new VM on the hypervisor of v48/v49; the user created the VM
  `assistant-team` with the shared AutoDeploy jobs on v49 (Define new VM,
  Deploy defined VMs); Job 109 — Configure RHEL OS registered and updated it.
- Adapt the existing installer instead of writing a new one: remove the VM
  parts, keep install and functional test.
- Use the TRA-dev building blocks of the AutoDeploy use case deployer; keep the
  credential "Assistant Team inputs" for the saved logins and the Vertex project
  (simpler options without it were offered and declined).
- Agent choice, approved by the user: reuse the Base credential
  "AutoDeploy - Hypervisor SSH" (a separate use case repository cannot read
  AutoDeploy shared Vault values; copying the key was rejected), move the
  settings into AAP inventory variables, and drop the proposed `deploy-vars/`
  folder.
- Rejected: installing into the TRA-dev VM (size, removal and isolation risks).
- Open question to the user: a separate login-refresh job; agent view is that
  one job (optionally with a tag) is enough.

Implementation `691efc5` (2.2.0): `playbooks/aap-infra.yml` becomes
`playbooks/deploy.yml`; VM creation, VM setup, lifecycle receipts,
`shutdown.yml`, `retire.yml` and their tests are removed; `community.libvirt`
and `community.general` leave the requirements. Validation: syntax check with a
local stub of `podman_image` (the workstation lacks the certified collection),
expression test of the two inputs. No AAP run of 2.2.0 yet.
Private companion 0.6.0: `4de7550`. AutoDeploy catalog entry: `95e2ca1`.

## Publish concise UBI TODO 2.1.2 — 2026-12-13 14:43 CET

Commit `05f02e4b6b79deb80ba7fe695c79b42d04bcf8ff` was independently matched
on remote main after SSH push. Documentation/version checks passed; this receipt
stays within **2.1.2**. The four-line TODO remains deferred; runtime is unchanged.

## Keep the deferred TODO concise — 2026-12-13 14:41 CET

The user requires a high-level TODO summary with its critical hold and finish
check. Condense the UBI 10 item; prior decisions remain in this history. Advance
the documentation patch to **2.1.2**; no image or runtime change is included.

## Publish deferred image-work documentation 2.1.1 — 2026-12-13 14:38 CET

Documentation commit `6bc88837ab3532af52bec14e62c0fe4557121a76` restores the
deferred UBI 10 TODO, links it from README/TLDR and advances VERSION to **2.1.1**.
After the normal SSH push, an independent remote-main lookup matched that exact
commit. Prior target-decision commits remain ancestors of the published branch.

Scoped paths, relative links, whitespace and version consistency passed. README
and TLDR now record verified publication. This receipt is part of the same
**2.1.1** documentation delivery, without another version increment. Deferred
image work remains held; application, images and runtime are unchanged. No
functional/deployed test or formal review acceptance is claimed. Transferred
tracker-record closure is a separate audit step.

## Restore the deferred UBI 10 backlog — 2026-12-13 14:33 CET

The user requested review of unfinished records and transfer of deferred work
into each owning project's TODO. The earlier UBI 10 target was already published
in `a19f81d` with history `f046fb53ebee8efaa8cb726b172c0a05b56315cd`.
The 2.x rewrite removed TODO.md while retaining the historical deferral; current
source still selects pinned Debian Node images. Restore one concise TODO entry
instead of reviving old deployment stacks or claiming the image work was done.

UBI 10 remains the selected future Node-image target, comparing its Node.js 22
minimal/full candidates. UBI 9 is only a demonstrated-compatibility fallback.
Preserve actual guest/runtime verification, rootless isolation, pinned native
CLIs, account separation and private MCP. Earlier CPU results are historical;
Python/Vibe base selection is separate. Current bases/download behavior remain.

Advance VERSION to **2.1.1** under this repository's documentation PATCH rule and
keep README/TLDR consistent. This documentation supersedes old reliance on a
Beads-only deferred backlog without changing the original explicit hold. It
selects no new architecture, component, image build, credential or live action.

The full current review-policy README at official revision
`ee8db41797988d4e9b9fbfdf7c7b66f4dc410a36` was read through a fresh SSH clone
after the normal online page reader failed. Validation is limited to the scoped
documentation, links, version consistency and whitespace. No functional/AAP
review or deployed test is claimed. Publication and transferred-record closure
remain pending; the resulting documentation commit reference follows delivery.

## Publish lifecycle source 2.1.0 — 2026-12-13 13:04:14 CET

Implementation commit `f502f50e9d9f2aa22506261cc77b205858b8f884` contains the deployment receipt/provider-reference
feature, documentation and version metadata. After SSH push, a fresh remote main
lookup matched that exact implementation commit. This publication record
supersedes the pending delivery status at earlier checkpoints; it does not claim
live deployment, cross-AAP retirement, full pinned deployment syntax or formal
review acceptance. Application code and runtime services were unchanged.


## Lifecycle feature delivery preparation (2.1.0) — 2026-12-13 12:59:49 CET

Agent delivery preparation for the previously user-approved deployment receipt
and cross-AAP shared VM consumer feature. Advance the authoritative VERSION from
2.0.2 to 2.1.0 as a minor feature release. Keep the application unchanged and
preserve the dated label, inventory-reader and earlier lifecycle-draft records;
the old draft's coincident version number is not current publication evidence.

Current documentation distinguishes actual capabilities host UUID/domain UUID
from aliases and describes full verified `referenced_vms` records separately from
creation provenance. The shared AutoDeploy registry preserves exact consumers,
retains a needed guest and retires a proven deployment-created VM only after its
last consumer releases it, as one volatile unit. Preserve pre-existing guests,
separate workload-created resources and shared backend/base images. Unknown
guest mutation and unproven firmware remain explicit holds in this producer.

Document the shared runner's deliberate hold when retained VMs coexist with
outside-VM effects/hooks that lack sharing-aware reversal proof. Assistant's
current installer emits no such external effects/hooks; its application changes
are contained in the deployment-created guest. No new uninstaller, helper,
credential source, infrastructure operation or architecture is selected here.

Source evidence remains the historical 12-test receipt run and four affected
provider/reference cases; no later full-suite, live cross-AAP retirement or
deployed acceptance is inferred. Full pinned deployment syntax remains unverified
against the required system-role version. This preparation changes VERSION and
documentation only. Root coordinates serial commits, implementation commit
references and fresh publication evidence; those steps remain pending.

## Shared VM producer source verification — 2026-12-13 12:58:10 CET

Implemented the previously approved native provider/domain identity evidence.
The producer reads actual libvirt capabilities host UUID, keeps full creation
proof separate from selected created/reused consumer references, rejects nil or
changed provider identities, and does not upgrade pre-existing/reused resources
to created. References do not authorize unknown guest bootstrap.

Four affected native provider/reference cases passed in68.217s on core2.20.10/Python3.12.15: new creation, owned repeat, provider mismatch and nil identity. The earlier12-test receipt suite result is historical pre-provider coverage; no new full-suite result is claimed.
The existing strict unknown-guest mutation refusal remains unchanged. Receipt-aware tests require the matching shared read-only XML/provider guard and the existing EE lxml runtime; no dependency was installed. Whole created guests stay volatile units as separately approved.

Native producer task lint is focused/offline using existing tooling; source
fixtures substitute external effects and do not establish live deployment or
removal. No provider/guest API call, secret decryption, dependency installation or
Git operation ran. General version negotiation remains deferred. Publication and
actual functional acceptance remain separate; implementation commit references
will be recorded by the coordinated serial delivery.


## Shared VM consumer identity evidence — 2026-12-13 12:32:22 CET

Recorded before producer code changes. The user approved one shared, whole-file
Vault-encrypted VM registry in the existing private AutoDeploy CaC repository,
alongside per-AAP state, with consumers keyed by AAP-instance/project pairs.
Only the last consumer may retire a proven deployment-created VM as a volatile
complete unit. Keep original creation provenance while any consumer remains;
adding a reference cannot turn pre-existing/reused guests into created resources.
Exact original user-message time is unavailable; this is the source record time.

This project supplies actual provider/domain identities for selected created and
reused guests. Read the libvirt capabilities host UUID through existing read-only
virsh because the pinned native libvirt collection lacks that capability. Use
provider UUID plus domain UUID, never a hostname alias, IP or credential field.
Existing exact disk/NIC/NVRAM creation receipts remain authoritative for deletion;
references do not authorize unknown guest mutation or bootstrap. Unknown or
mismatched provider evidence must stop, not be guessed from current aliases.

Reuse existing protected state/CAS/Vault/credential mechanisms. No service, CMDB,
new dependency, helper framework or live target action is authorized by this
producer change. General shared-object versioning remains deferred. Status:
decision documented before implementation; source tests, publication/versioning
and live acceptance will be evidenced separately by the coordinating delivery.


## Deployment receipt source verification — 2026-12-13 12:16:24 CET

Implemented the previously approved native receipt boundary around shared VM
provisioning. Tracked mode validates sibling protected input/output files and
same-instance prior provenance, rejects unknown existing guests and disk/static
DHCP/lease collisions, captures successful creation facts plus exact live domain
UUID/disk/NIC/DHCP evidence, and preserves the earliest baseline on owned repeats.
The existing shared read-only guard checks owned guests before convergence and
both live/persistent definitions before completion. Only a successful existing
model-free functional test can complete the receipt. Ordinary untracked behavior
and the application source are unchanged. Unexpected unproven firmware remains
an explicit incomplete case in this BIOS-qualified path.

Verification: 12 tests passed in166.373s on the existing network-disabled CaC EE
(core2.20.10/Python3.12.15). Fixtures run the actual orchestration/tasks and shared
identity guard; libvirt/provisioning and guest-application effects are isolated
fixtures. They cover new/owned/untracked paths, collisions, partial failures,
functional failure, persistent UUID drift, extra storage and unproven firmware.
YAML/Python/whitespace checks passed. Four new task files passed focused strict
production-profile offline lint with0 failures/0 warnings (lint26.8/core2.16).
The first fixture run exposed a source YAML scalar formatting error and fixture
local-become setup; both were corrected. A later owned-repeat fixture lacked the
shared guard's new persistent-XML virsh boundary; its corrected focused repeat
passed before the final full suite. These are development checks, not a formal
project review or live application/retirement acceptance.

Full pinned deployment syntax remains unverified because the inspected local
system-role cache is1.23.0 rather than required1.120.5. No dependency was installed
or substituted as passing evidence. Publication/versioning and real authorized
AAP deployment/removal remain separate delivery steps; the implementation commit
reference will be recorded after coordinated publication.


## Deployment-created guests are volatile complete units — 2026-12-13 12:15:12 CET

The user clarified the approved removal boundary: retire a deployment-created VM
as a complete unit, including later workload data and snapshots inside that VM.
Pre-existing VMs and separate resources later created by workload jobs remain
preserved. Exact original user-message time is unavailable; this is the owning
source record time. This supersedes any interpretation that data/snapshots inside
an owned deployment VM must survive its retirement.

This scope clarification does not authorize deleting shared backend/base images
or unknown storage. Keep earliest creation provenance and repeat/identity guards.
AutoDeploy owns the generic bounded VM/snapshot cleanup implementation; no
Assistant application change or new deletion method is added here. Live removal
acceptance remains unperformed. This documentation entry selects no target and
creates no new deployment or credential authority.


## Deployment-only removal receipt boundary — 2026-12-13 12:02:04 CET

Recorded before code. The user's approved cross-project lifecycle removes only
Deploy UseCase effects, preserves shared/pre-existing and later workload-created
resources, and requires complete provenance and guarded reversal. The parent
implementation assigned this owning Assistant-team receipt stream under
`bead-wd-hzqm.5`; exact user-message time is unavailable.

Implement native YAML receipt tasks around the existing shared VM provisioning
and the unchanged in-guest application installer. The inspected deployment's
external effects are the generic VM/domain disk/DHCP resources; it does not
configure external DNS, a proxy or a new libvirt network. Reuse shared retirement
and its read-only identity guard rather than add another provisioner, application
uninstaller or helper script. Existing community.libvirt 2.4.0 is retained for
libvirt: the selected certified host roles do not expose that capability.

A tracked unknown pre-existing VM cannot be reversed safely after convergence;
stop before changing it. An exact previously recorded deployment-created guest
can be converged because removal retires that same guest. Capture actual new
creation facts, preserve earliest baseline/cumulative evidence, and mark complete
only after the existing model-free functional test succeeds. Do not infer success
from a VM name, a launched job or partial playbook progress. Ordinary untracked
deployment remains available with its existing semantics. No application, model,
credential, access or live-target decision changes.

Status: scope documented before implementation. Focused native fixtures and
source checks will be recorded after execution. Live deployment/removal remains
unverified. Root coordinates versioning and publication; no implementation commit
exists yet for this entry.


## Project label coverage (2.0.2) — 2026-12-13 10:38:28 CET

User decision: use `assistant_team` as the canonical project label on supported
AAP job templates, workflow templates, inventories and schedules, superseding old
project labels. The active template definitions already use the selected name.
Add the same explicit desired association to the 1 owned
inventory; keep runtime variables, SCM behavior, resource state and workload code unchanged.
The inventory-module capability gap is handled by the coordinated AutoDeploy
post-apply association step, not an unsupported module argument or a new helper
in this project. The explicit `labels` metadata is ignored by the existing CoP
inventory role until that step consumes it. No schedule is created or enabled.

Public 2.0.2 and private 0.5.1 form this metadata/documentation
patch. Source checks and exact-label/data-preservation comparisons are recorded
at handoff; live apply/readback is separate and is not claimed by this entry.
The existing absent-resource markers and historical archives remain unchanged.
The exact-label source check passed for all three active job templates and
the owned inventory. Non-label inventory data matched the previous revision,
and whitespace validation passed. No application, provider or deployed workload
test was needed or performed for this source metadata correction. Actual label
application and readback remain a separate coordinated acceptance step.

Label CaC implementation: `6c386a01f700c1b063412158bc64a22f656ef03f`.


## Read AutoDeploy standard inventory (2.0.1) — 2026-12-12 17:49 CET

Implementation commit for the source changes in this entry: `19455300570875749588711a5ff951bb6e91ca38`.

Verification follow-up, 2026-12-12 17:52 CET documentation: actual changed
shared-input tasks passed in cached core2.20.10. Full public `aap-infra.yml`
syntax remains incomplete because the existing local collection set cannot
resolve the unchanged `redhat.rhel_system_roles.podman_image` in the image-build
tasks. No dependency was installed or module changed; this tooling gap is not a
passing full syntax result or a confirmed deployed defect.

The user resumed the previously selected private Git inventory rollout. Its
AutoDeploy data moves from CoP object variables to standard inventory
`all.vars`; this paired consumer correction selects that mapping directly,
retaining the existing shared-value inputs and secret handling. The matching
private 0.5.0 infra input supplies the new relative path; the obsolete
inventory-object name selector is removed. No application, VM lifecycle,
credential source or target-selection decision changed.

Actual production read/select tasks passed under cached AAP EE core2.20.10
(Python3.12.15) with canonical new inventory and an unrelated undefined
runtime-template fixture. Older local core2.16 fails the lazy-template case,
so no support for that older core is claimed. No live apply, deployment or
application test ran. This source preparation is not publication or formal
review acceptance. Implementation commit will be added after coordinated commit.

## Reconcile continuation, publication and acceptance — 2026-12-11 18:16 CET

The user's 2026-12-11 decision makes owning repository knowledge and IaC the
continuation baseline, without chat restoration, the prior Beads DB or a shared
Dolt service. Beads remains live task tracking; protected credentials remain
external inputs under their existing rules. Exact message time is unknown.
This documentation records existing decisions and evidence, not a new design,
source release, native approval or deployment.

Direct SSH ref/source checks found public main
`76051765266d5a883457668b1e53704a7e3fe27c` (2.0.0), private main
`b5f7f3c8f59eb75ce03648e47bdc8a4192484aaa` (0.3.0). All other public branch tips
predate the December rewrite; no published branch/tag supplies the later local
lifecycle pair. This corrects the closed-task claim of published 2.1.0/0.4.0;
why that claim differs from current refs is unknown. Original working trees and
their later commits are preserved. No executable/CaC draft is republished here.

The Ansible-only rewrite implementation is
`58e34f9e1af2a9799b1b564178e2310f4266b427`; the user chose MAJOR 2.0.0 in
`b91feb64846cfe83c6225ec2178c7e83d7d31e71`. The later user-selected VM sizing is
4 vCPU, 16 GiB RAM and 20 GB disk (private implementation
`b5f7f3c8f59eb75ce03648e47bdc8a4192484aaa`), superseding the earlier agent's
8 GiB/40 GB choice below. The December 9 deployment and model-free functional
test passed, collected by 03:56 CET, after AutoDeploy corrected its infra local
connection (`c9802e2`). This supersedes the earlier "not pushed/not deployed"
checkpoint for the 2.0.0 rewrite, without claiming provider-backed acceptance,
formal application review, or fresh-agent recreation.

Documentation implementation: `899f185c892e83e4c38f46902ebd8c23854e91c7`.
Only Markdown changed; executable/configuration/Vault/version files are
unchanged. File-scope, whitespace, local-reference and public added-line
privacy checks passed. This is documentation verification, not runtime or
recreation acceptance.


## Preserve the approved generic lifecycle handoff — decision 2026-12-09 CET

The user selected per-OS generic VM deployment and one OS-independent shutdown
and retire pair owned by AutoDeploy. Shutdown escalates guest shutdown, ACPI,
power-off; retire unregisters reachable RHEL guests and removes selected runtime
VM/disk/snapshot/DHCP/inventory/DNS state while preserving declarative Git CaC.
The choice supersedes the interim project-owned lifecycle design below; exact
user-message time is not retained here. It does not authorize an operation.

Prepared local public implementation
`63a02191f7ebe440f26d030cdf8883f9c9d3d29b` (2026-12-09 08:39:45 CET) removes
`playbooks/shutdown.yml` and `playbooks/retire.yml`, adjusts requirements/infra
comments and documents generic lifecycle usage. Paired private implementation
`3659acb7874096450ac2e0067f8c75259c32c44b` marks the old templates and hypervisor
host absent and retains the functional-test template. The shared catalog must
map this use case's RHEL VMs to `assistant_team_infra_vm`. State-absent entries
are an agent implementation choice for removing existing controller objects.

Those drafts are not on the current published refs. The README supplies the
handoff contract so continuation does not require the original checkout. Their
integration and the existing generic-lifecycle native approval blocker remain
with the owning workstream. No lifecycle job, code merge or runtime test ran here.

## Preserve product and authentication boundaries — reconciled 2026-12-11 CET

The user retained all five harnesses, all eight login profiles and all four
hidden roles on 2026-12-08. Profiles without roles are configured only (`tbd`).
The user chose best-effort missing-only saved-login restore and manual refresh,
removing the old automatic refresh/transfer/recovery stack. Vertex settings come
from private CaC; the deployment installs the Google Cloud CLI for work-profile
ADC login. Model access remains separate from local credential evidence.

The user also requested dynamically definable roles, but explicitly limited WF6
to Ansible, leaving the application unchanged. Source still fixes eight role
names in `app/routing/connector-team.py`; deployment profile assignment does not
implement arbitrary roles. Preserve that known limit rather than silently
expanding application scope. Hidden-reader privacy, separate private/corporate
connectors and allowance exhaustion without paid fallback originate in earlier
recorded decisions, including `15fc0046de7bedc0134d24f69f32e1a25ca84130` and
`bbd190028c4dfa3e402b1406388697d8674df6e8`. Current connector prompts explicitly
lack real tools/account credentials. This review supplies no such integration,
new provider permission, Slack service or Llama Stack/RAG component.

## Retire unregisters the VM from Red Hat (2.0.0) — 2026-12-08 19:02 CET

User decision (2026-12-08 CET, in chat): "Assistant Team - Retire VM" first
unregisters the VM from Red Hat (certified `redhat.rhel_system_roles.rhc`,
`rhc_state: absent`, unreachable VM tolerated), like the AIOps and sniper
destroy jobs, so rebuilds leave no stale registrations. Interim: the shared
"AutoDeploy - Retire RHEL VMs" job template (decided, built after the full
test) will replace this playbook. Part of the unreleased 2.0.0.

## Version 2.0.0 for the lean rewrite — 2026-12-08 18:08 CET

User decision (2026-12-08 CET, in chat): the lean rewrite is a MAJOR release,
2.0.0 instead of the provisional 1.13.0 of the entry below.

## Lean rewrite of the deployment (1.13.0) — 2026-12-08 14:10 CET

Who: user decisions of 2026-12-08 (CET, chat); implemented by the agent
(Claude), local commit, not pushed. Basis: the review
`assistant-team-analysis/00-overview.md` (+ 01-03) of HEAD 46e3073.

User decisions:
- Scope: only Ansible code rewritten. The application (team CLI
  connector-team.py, project-team.py, hooks, login helpers native-cli.py and
  login-result.py, vertex-runtime.py, passive readers, project extras
  archive/rename) is unchanged and deployed as before.
- All five harnesses and all eight login profiles stay; profiles without a
  role are "tbd" (installed, login possible, no container). The four hidden
  roles stay. The team composition is configuration in the private CaC, one
  source used by the deployment.
- Saved logins: restore best effort (restore what exists, report missing,
  never fail); manual refresh; the refresh, transfer and recovery stacks and
  their job templates are dropped.
- No isolation firewall/release (external AutoDeploy clone and its four
  credentials dropped).
- VM: generic RHEL 9.9 image through AutoDeploy's shared role rhel_vm, built
  by the deployer's infra node; fixed host in the private CaC, no runtime AAP
  registration; address in the assistant team range .40-.49. Shutdown and
  Retire job templates kept (retire = VM + disk <name>.qcow2). Dropped: auth
  recovery/transfer test job templates, "Generic Linux VM Deployment",
  "Deploy AIOps Linux Demo VM" and src/deploy_linux_vm.yml (the rewritten
  AIOps use case does not use them).
- Secrets: one env_variables.yml with inline vault values (vault ID cac), no
  custom credential type with file injection, no second vault password.
- Vertex: the deployment writes project, region and models of claude-work
  and gemini-work into .vertex.json and the Gemini settings; Google Cloud CLI
  installed by default.
- Dropped: shared-hypervisor protection, inventory-registration repair,
  job template/credential bootstrap via uri, legacy/migration roles,
  alternative entry playbooks, deploy-environment.py + callback, dead and
  repair Python, duplicated copies, play-wide no_log, the temporary
  no_log: false of the secret loader.
- Kept: Podman host, one image per harness, Agents Connector broker, app
  file deployment, systemd user units, native CLI copies in the profile
  directories, the on-VM check validate_projects.py.
- Tests: the offline suite (8,020 lines) replaced by the functional test
  playbooks/functional-test.yml (README, "Functional test").
- Version: 2.0.0 would be the semantic bump (MAJOR = user decision); 1.13.0
  is used until the user decides.

Result: playbooks/aap-infra.yml (VM + install + test), role assistant_team
(host, images, connector, profiles, logins), functional-test.yml,
shutdown.yml, retire.yml; application moved unchanged to app/. Removed
src/ (36 roles, 18 playbooks, plugins, tooling), tests/, docs/, release
notes, TODO, session rules and other process documents (Git history keeps
them).

Agent choices (2026-12-08):
- Application files moved to app/ (git mv, content unchanged) to separate
  product and deployment; the source-tree fallback paths of the application
  (parents[3]/lib) are not used on the VM.
- One image per harness: the tmux/python3/procps layer folded into the two
  Containerfiles; image names stay assistant-connector-<flavour>:<version>
  (what connector-team.py starts).
- Images built with redhat.rhel_system_roles.podman_image (module of the
  certified collection, used before) instead of containers.podman.
- CLI copies leave the images through a `podman run … tar | tar` shell pipe
  (gap: no module; keeps ownership and labels); hard-linked copies for the
  second account of the same CLI as before.
- Saved logins stored as a YAML list {path, content(base64)} (7 files, about
  10 KB): small enough for one inline vault value, so no encrypted file; the
  .vertex.json entries of the old snapshot became configuration.
- All eight profiles enabled in environment.conf (seeded once; `team setup`
  changes it); the Codex config.toml written for both Codex profiles (seeded
  once), as the old restore did for restored profiles.
- Global role directories only hold profile.json and the four directories;
  the role prompt files at the global level (non-project mode) dropped.
- VM size 4 vCPUs, 8 GiB, 40 GB (old: 2, 4 GiB, 20 GB): eight containers per
  running project at up to 768 MiB each.
- Job template "Assistant Team - Functional Test" added to rerun the test
  after a change or before a demo.
- Guest operator guide replaced by a short command guide (old: 635 + 352
  lines of history).
- CI workflow, pre-commit, bump-version and quality wrapper removed with the
  offline suite; ansible.cfg removed (no needed setting).

Verification (offline, no VM, no AAP): YAML load; `ansible-playbook
--syntax-check` of all four playbooks with ansible-core 2.16 and in
ee-proj-aap-cac:2.0.0 (core 2.20.10) with AutoDeploy's roles; ansible-lint
clean except the unresolved podman_image module in the lint environment;
Jinja of the role rendered with the private configuration (roster,
environment.conf, .native-install.json, links, Vertex files equal to the old
snapshot's values). Not verified: a deployment on the test hypervisor.

## Adopt the bounded Windows Source policy repair — 2026-11-15

Implementation `ece619be5a6aeda24e8bb3d831e4fab8128c43a9` selects reviewed
AutoDeploy `a03507614a4e8812bd0d39031bb1a974b7bd78ac` (0.62.7) for the
existing Linux recovery lifecycle caller. That minimal immutable dependency
reconciles only proved missing canonical Windows release identities from the
same generation and hypervisor, preserving exact guest, production and policy
guards. Other caller runtime settings and permissions remain unchanged.

Current source documentation, role documentation and both installed operator
guide templates describe the maintained pin and its bounded behavior. All
34 focused recovery, complete-deployment and upstream caller tests passed
offline under cached Core 2.20.10. The public test copy ran inside the normal
container filesystem with networking disabled and host access settings
unchanged. Publication and controller synchronization do not establish live
automatic-repair acceptance; that remains a separate deployment gate.

## Select the existing Core 2.20-compatible publication dependency — 2026-11-13

Implementation `536b51f6ae9dd562e279a84466a6d668649ca402` (1.11.22) advances
the existing shared AutoDeploy dependency from `bdda318` (0.50.0) to
`f22171b8ea6635888d280eb317d24863341197af` (0.62.3). The old YAML serializer
subclassed AnsibleDumper, which Core 2.20 exposes as a factory. Loading that
dependency could therefore abort publication after guest verification. Select
the already published compatible source instead of adding another serializer
or changing the caller's roles. The immutable-pin guard also refuses the former
pin; native policy, identity, credentials and publication ordering stay intact.

The old import failure was reproduced in cached Core 2.20.10. The selected
serializer passed a real native YAML roundtrip with value and literal-tag
preservation, and the existing eleven recovery tests passed in that runtime.
The ten complete-flow, two retirement and two version-policy fixture tests,
scoped production role lint and affected deployment/retirement syntax checks
also passed. Broader complete-deployment
syntax remains limited by the locally unavailable RHEL system-role
`local_semodule` module; no dependency was installed for this repair.

Source and installed operator-guide templates now agree on the pin and the
existing `guest_config` continuation for an already verified guest. Local
checks and source publication do not establish native guest publication; that
continuation remains the live acceptance gate. No VM, AAP object, private
configuration or firewall was changed by this implementation. This documentation
checkpoint is 1.11.23.

## Preserve strict VM memory verification with native Ansible conditions — 2026-11-13

Implementation `4a66ad8e86731ce5d9431c42a8c7e76d96f8d0ca` (1.11.20) makes the existing libvirt memory
assertion a YAML folded string. The colon inside its regular expression caused
the former unquoted value to parse as a mapping; native Ansible refused it with
"Conditional expressions must be strings" before comparing the allocation.
The equality, resource inputs, protected output and existing credentials are
unchanged. No broken-conditional allowance or relaxed memory check is added.

The actual corrected task passed with exactly 20 GiB and refused both 4 GiB
and 24 GiB in the existing Ansible Core 2.20.10 execution environment. Focused
production lint passed for the VM role, and deployment syntax and whitespace
checks passed. These checks used local fixtures; live guest completion remains
a separate configuration-only operation through `guest_config`, preserving an
already created VM. Source and installed operator-guide templates describe that
recovery path. This documentation checkpoint is 1.11.21.

## Read Zabbix permissions from their VM configuration section — 2026-11-09

Implementation `0c4ef80efbfd36b0194beb4675d32731bb6fcff4` (1.11.16) advances the
existing shared lifecycle source from AutoDeploy
`b1587dc7e76df7320815fc8199be1a98144e2fe5` (0.49.10) to
`bdda318620ae30ebea455376442dc509ec7fb583` (0.50.0). This documentation
checkpoint is 1.11.17.

The reviewed producer places each instance's Zabbix permissions under
`zabbix.configuration.firewall`, keeping configuration with that VM. Its shared
native reader rejects the former parallel top-level firewall section. Assistant
preflight reads the maintained public dependency directly; release, HTTP/HTTPS
bootstrap and retirement also require overrides to match that default. Updating
only a private setting cannot substitute for this source change.

All caller entrypoints and source-authentication bindings remain unchanged, as
do native firewall readback, pinned targets, guest verification, production
exclusions and job-local cleanup. Source and installed operator-guide templates
now describe the same pin and rollout constraint. Publish and synchronize the
coordinated consumers and matching encrypted CaC layout before running lifecycle
jobs. Old callers cannot safely consume the nested layout; new callers refuse
the former layout. No compatibility fallback or alternative store was added.

Eleven recovery tests, ten complete-flow tests, two retirement tests and two
version-policy checks passed. The native guard test accepts only the maintained
pin and refuses the former or unrelated pins for all four operations. Scoped
strict production role lint and three deployment/retirement syntax checks passed;
syntax retained only the expected unmatched-host notices for an empty test
inventory. These checks use local fixtures. No live VM, firewall, AAP object or
private configuration changed, and live consumption remains to be verified.

## Use shared native firewall readback for recovery consumers — 2026-11-09

Implementation `259078c22d5786cd3756293ed8e56cb922987509` (1.11.12) pins the
existing release/retirement role to AutoDeploy functional source
`90edda0546fe149d317846d8d257fefe7abf6319` (0.49.0). This documentation checkpoint
is 1.11.13. A saved revision override must match that maintained default, so an
older value cannot silently restore the retired firewall helper path.

Before storage inspection, the recovery preflight uses the same shared native
prepare/readback/finish tasks and current encrypted policy. Exact mismatch stops
without applying policy. Existing Machine/Vault/source credentials, host/guest
identity and VM checks remain. The required Hactar source revision and independent
production identity are supplied through existing protected launch variables;
they are not inserted into the strict VM-resource schema or a new store. The
certified firewall collection was already declared. Public/home operator guides
describe the same prerequisites and remaining live-verification boundary.

Eleven focused recovery tests passed, including native Ansible drift refusal
before storage, cleanup and wrong-hypervisor protection. Final-pin checks also
proved refusal of stale saved values for release and retirement. Scoped strict
production lint, deployment/retirement syntax, Python compilation and whitespace
checks passed. Syntax-only empty-inventory notices remain. No private data,
production project pin, AAP configuration, VM or firewall changed. A fresh AAP
software/lifecycle run of this source remains unverified; earlier staged
acceptance belongs to its recorded revision.

## Publish verified Linux connection variables for downstream consumers — 2026-11-08

Implementation `1ee9e4b` advances the existing public helper default from
AutoDeploy `41c77d2` to reviewed `785e613` (0.48.13). The producer already verified
and saved the guest user/port inside `vm_resource`, but omitted the ordinary
Ansible host variables needed by AIOps. The published shared correction retains
that same verified material as `ansible_user` and `ansible_port`; it changes no
credential, login, routing or policy interface. Reuse the existing dependency
pin rather than adding a private profile field, wrapper or inventory repair.

The current companion capture also references its maintained guarded Linux
utility as the eighth ordinary template. Source and home guides now describe
that already approved inclusion; the original seven definitions stay intact.
No private ciphertext or pinned test-project reference was changed by this
public caller update.

Twenty-three existing recovery, complete-flow, retirement and version-policy
checks pass, as do three deployment/retirement syntax checks and scoped strict
production lint. The selected-successor full software/normal-retirement test
passed on the earlier pinned `73a74ac` (1.11.8), with corrected package provenance,
CLI and model-free project validation, preserved other guests/source image and
complete owned cleanup. Provider authentication and model requests were excluded.
That acceptance is not rewritten as a runtime test of the new helper pin; its
normal minimal-guest consumption remains the next separately authorized step.

## Preserve a genuinely absent retirement guest — 2026-11-05

Implementation `73a74ac` pins the existing published AutoDeploy correction
`41c77d2` (0.45.3). The earlier dependency expanded a missing guest into empty
text inside a nested Ansible mapping, so a normal retry failed after physical
and shared cleanup. Its shared plan now builds one complete mapping and retains
the true null guest in both templating modes. A read-only native plan with that
actual absent value succeeds; no guest identity is guessed or fabricated.

Reuse the published fix rather than introducing a second implementation or a
manual inventory deletion. The separate execution inventory, scoped lifecycle
credential, domain/disk absence checks, production exclusions and cleanup remain
unchanged. The prior failed preview remains historical evidence, and normal
preview/apply must verify completion after the metadata import.

## Separate retirement execution from the managed inventory — 2026-11-05

Implementation `137e198` adds an early AAP prerequisite check: retirement must
run from a different inventory than the managed Assistant inventory named by
its existing lifecycle credential. Controller rejects host deletion with HTTP
409 while any job uses the host's inventory, including retirement itself; an
execution limit does not avoid that conflict. The observed run completed native
and shared cleanup but correctly remained failed when its final host deletion
was refused. That historical failure is not rewritten or replaced by a manual
API deletion.

The private capture reuses an existing compatible hypervisor-only execution
inventory and retains the same managed inventory, credential, token scope and
identity/production checks. No inventory, job, credential type or grant is added.
The focused native verified-HTTPS regression reproduces the original conflict,
refuses it before any physical stage and succeeds with separate inventories in
both templating modes. Production lint and whitespace/privacy checks pass.

## Use the actual completed DNF check for guest provenance — 2026-11-05

Implementation `7172d77` corrects the caller's update-result reference to
`__linux_updates_remaining_updates`, the register produced by the real update
role. A completed model-free deployment at `4b7c096` passed DNF verification,
all four CLI builds/checks, project isolation validation and normal final release,
yet its generic artifact retained `packages_updated: false` because the caller
read a name missing two leading underscores. The independently reported
`linux_vm_dnf_updated: true` and that inaccurate generic flag remain distinct
historical evidence; no saved flag or old artifact is fabricated or rewritten.

Future provenance is true only after the actual successful check. Skipped
checks remain false, and pending updates stop the task sequence before successful
provenance can be published. The complete-flow fixture now derives the register
from the real producer rather than copying the caller's former typo. Six native
producer/consumer cases, ten complete-flow regressions, production lint, Python
compilation and privacy/whitespace checks pass. The shared `eb806b7` dependency,
credentials, provider settings, current live Project pin and all isolation guards
remain unchanged. No heavy software rerun is needed for this metadata correction.

## Read publisher settings from each current checkout — 2026-11-05

Implementation `4b7c096` pins reviewed AutoDeploy `eb806b7` (0.45.0).
Ansible caches action modules by name, so a later lifecycle call could retain
the first checkout's module after normal cleanup removed that directory.
The shared publisher now resolves both runtime encrypted-settings reads from
the current native action-plugin path. Missing or invalid paths refuse the
operation without falling back to a cached directory.

Per-invocation cleanup, authentication, guest ownership, saved-policy checks,
HTTP approval and final-release ordering are unchanged. The correction adds
no job, credential or retained checkout. Four native cases covering both
templating modes and both publisher paths reproduced the original failure
after deleting the first root and passed with the correction. The shared
combined checks, pin lint, version policy and staged privacy checks pass.
Publishing this dependency update runs no deployment and claims no successful
current application retry or retirement.

## Add explicit HTTP bootstrap for the selected generic test guest — 2026-11-05

Implementation `14a5aaa` reuses the existing pinned AutoDeploy role at
`85ee77d` (0.43.0). Complete deployment publishes verified HTTPS ownership
first, then requests public IPv4 TCP 80 only when the selected encrypted
generic profile explicitly sets `container_build_http_bootstrap: true`.
The flag defaults off, requires its reviewed hypervisor pin and cannot be
borrowed by a different launch name. Private/reserved and production blocks
remain; full release still follows complete software and model-free validation.
Exact retirement removes only the guest's own permissions.

The owner retained current Debian images and HTTP downloads while the separate
UBI 10 rebuild remains deferred. This needs no additional job, credential type
or store. Failed CLI image builds retain their failure and write only message,
stdout, stderr and return code to unique private diagnostic files, with `0700`
directories and `0600` files. Controller output remains protected; invocation,
environment and credential fields are excluded.

Ten native deployment-flow checks, two native retirement checks, the both-mode
failed-build/secret-canary test, version checks and production lint pass.
The dependency is published and pinned, but this publication grants no access
and claims no completed current application deployment or retirement.

## Make UBI 10 the deferred rebuild target — 2026-11-05

Documentation implementation `a19f81d` clarifies the owner's chosen target:
rebuild the Node-based CLI images on UBI 10, comparing its Node.js 22
minimal/full candidates. UBI 9 is only a fallback for demonstrated compatibility
problems. Actual unprivileged workload checks on RHEL 9 are still required;
Python/Vibe needs a separate base choice.

Beads `bead-wd-b3j` remains deferred and authoritative. Current pinned Debian
images and HTTP downloads remain the present deployment choice. This wording
clarification changes no image, build, deployment or isolation policy.
Documentation scope, privacy and whitespace checks pass.

## Keep Debian builds and defer UBI evaluation — 2026-11-05

Documentation implementation `4dc7103` adds a reference to deferred Beads
`bead-wd-b3j`, which remains authoritative. The owner chose the current pinned
Debian bases and HTTP package downloads for present acceptance. The unapproved
Node CA-export/HTTPS preparation is not part of that choice and is removed
from the working proposal; protected build diagnostics remain a separate
approved change.

Future Node-image evaluation will compare UBI 10 Node.js 22 minimal/full,
verify the actual RHEL 9 guest's x86-64-v3 CPU and unprivileged workload
compatibility, and use corresponding UBI 9 images if needed. Red Hat's policy
describes workload-specific support rather than blanket compatibility.
Python/Vibe requires its own base choice. This deferred work is not a current
deployment prerequisite and authorizes no base change, pull, rebuild or live
firewall action. Documentation/privacy and whitespace checks pass.

## Retain exact SSH pins across Controller port representations — 2026-11-05

Implementation `e1f0cce` repins the existing shared lifecycle dependency to
AutoDeploy `6de45e0` (0.42.2). During configuration recovery, guest SSH/root
verification succeeded before bootstrap planning rejected a live inventory port
returned as a canonical decimal string rather than its equal integer pin. The
reviewed shared correction normalizes only that field for exact comparison,
refusing malformed/different values and preserving every source-job, machine/key,
TLS and saved-policy guard. No live port or credential is changed. Thirteen
focused recovery/native retirement/version checks and scoped production lint
pass; the shared implementation has sixty-one focused/native checks. Actual
configuration-only bootstrap/software acceptance remains separately verified.

## Stop association-only repair before all normal plays — 2026-11-05

Implementation `c457dfa` ends every following normal deployment play during
explicit repair before Ansible can insert automatic role argument validation or
run always-tagged tasks. The live Check had passed all intended inventory and
native guest checks and correctly skipped its POST, then failed in the following
provisioning role validator. Whole-entrypoint fixtures now include actual or
representative argument specifications, explicit always-task sentinels and an
already existing provisioned guest group. The old boundary fails that fixture;
the correction passes both native modes. Six complete/failure/retry tests and
production lint pass. Normal deployment guards and behavior remain unchanged.
Association apply still requires a successful live preview and explicit review.

## Select one repair hypervisor by its existing host pattern — 2026-11-05

Implementation `1f1fbf1` uses the existing normal deployment condition of one
matched hypervisor host, followed by the same exact SSH/machine/profile checks.
The receiving inventory exposes a host alias rather than an identically named
group; the first live Check preview refused that shape before any remote/API
repair operation. Both native-mode role and whole-entrypoint fixtures now cover
a host alias without that group. The strict encrypted profile-name binding and
normal managed/production guards are unchanged. Five focused repair tests and
the two-mode alias entrypoint check pass; production lint passes. Actual Check
preview and any later association remain separately reviewed live work.

## Prepare ephemeral TLS trust during repair preview — 2026-11-05

Implementation `de5bc80` includes the existing inventory TLS preparation with
Check disabled only for those EE-local tasks. Otherwise Ansible would skip its
read-only trust discovery command and prevent a genuine Check preview. The
association POST still skips Check; verified API/native reads and all ownership
checks remain required. A real HTTPS regression exercises this exact inclusion
under Check in both native modes. Production lint passes. No live preview or
association was launched before publishing the correction.

## Continue only an interrupted fresh inventory association — 2026-11-05

Implementation `85f3f4e` adds the explicitly approved repair tag to the existing
complete-deployment job. Fresh provisioning had created one clone and inventory
host before its group request failed. Recreating the VM would overwrite useful
state, while using an administrator credential would widen the established
inventory-only access. The continuation reuses the original injected lifecycle
bearer, validates the exact encrypted versioned profile, pinned hypervisor,
current/saved native clone identity and address, and requires no current direct
or inherited memberships. Check previews without API writes; apply adds only
the existing managed group, verifies it and ends before provisioning/software.
Normal managed/production guards are unchanged; their existing TLS preparation
is reused without changing its content.

Five new focused checks include actual Ansible apply/check in both native modes
and pre-write refusal cases. Twelve existing inventory guards, three native TLS
checks, five complete-deployment/failure/retry tests and the additional two-mode
repair-only scheduling test pass. Real read-only native checks also passed for
the already created test clone. Production lint and syntax pass. Publication
is not live group-repair, software or retirement acceptance.

## Preserve typed inventory group association requests — 2026-11-05

Implementation `2d6ce1d` builds the host-association body as one mapping so
Ansible preserves its integer ID even with non-native templating. The previous
field template produced a JSON string. A deployment created its VM and inventory
host, then received HTTP400 when linking the managed group; the failed job did
not start guest software or isolation-policy changes. A real URI regression
reproduces the old string/400 behavior and verifies integer requests with both
native modes. Production lint passes. TLS verification, scoped lifecycle access
and inventory ownership guards remain unchanged. Repairing the exact orphaned
association and resuming configuration are separately verified live work.

## Complete exact recovery-guest retirement through shared lifecycle tasks — 2026-11-05

Implementation `618464ddefad2bbfe11bd0292d65f65fe3b2a383` integrates the existing
retirement template with reviewed AutoDeploy `1976a5a` (0.39.0). The owner wants
the separate disposable Assistant guest decommissioned after its successful
software test, including shared inventory and network policy. The existing
shared publication transaction supplies this cleanup; no new job, credential
type, state store or independent publisher is added.

The plan resolves exact saved ownership before physical deletion. After graceful
shutdown, the same UUID and clone inode/device must still match. The selected
domain and disk are removed before shared tasks verify both canonical disk paths
absent, remove exact static DHCP and bootstrap/full-release entries, and publish
the existing encrypted captures/source inventory. The Assistant row remains until
shared publication succeeds. Saved canonical/API ownership permits interrupted
retries without guest SSH; with both records absent, a repeat requires verified
physical absence and makes no further permission change. Dynamic lease cache is
reported, not edited. Unsupported host-service grants stop preflight; source
images, other guests, normal firewall policy and legacy retirement guards remain.

Twenty-eight focused checks pass, including actual two-mode complete retirement
and interrupted-publication flows, seventeen inventory/legacy guards and nine
recovery connection checks. Scoped production lint and three syntax checks pass.
The real shared dependency revision was published and independently verified;
these code checks do not claim successful live deployment or decommissioning.

## Preserve installed trust when a lifecycle CA is supplied

Implementation: `ca0c08c` (1.8.2).

A supplied public CA bundle replaced the execution environment's installed trust
when the inventory guard called its selected AAP internally. A read-only probe
of the actual runtime reproduced the failure without sending HTTP credentials:
default internal trust worked, the supplemental bundle alone failed, and combined
trust worked. The guard now preserves default trust and appends the declared CA
in a private job-local PEM, reusing it for existing inventory operations.
Certificate verification, protected logging, token handling and global defaults
remain unchanged. This follows the existing AutoDeploy trust approach rather than
adding credentials or an authentication fallback.

Fourteen focused tests passed, including eight real native TLS cases in both
template modes and existing ownership/production guards. Untrusted or malformed
CA input still fails before HTTP, and supplemental trust stays scoped. Three
entry-point syntax checks and offline production lint passed. The failed live
attempt stopped before any VM was created; successful live installation requires
the reviewed project pin and a new normal job.

## Verify complete recovery-host installations before full isolation release

Implementation: `e9fe7a0` (1.8.0); shared dependency: AutoDeploy `2795c13` (0.38.0).

The complete deployment reuses the existing verified generic-guest publication
and permission tasks. It first proves authenticated base identity and root
capacity, then requests only the separately approved public IPv4 HTTPS bootstrap
permission. Full release follows successful updates, software installation and
model-free project validation, retaining production protection and normal host
firewall rules. A failed base, bootstrap or installation cannot enable early full
release. The generic Linux playbook keeps its previous ordering; package-update
metadata follows the actual final update check.

Canonical versioned guest names are accepted alongside legacy numeric names
without weakening exact inventory ownership or production retirement protection.
Retirement reads its existing dedicated encrypted retirement input instead of
the fresh-deployment input. Existing profile and provider-authentication files
remain separate from selected recovery-host profiles; the supported restore flag
can defer provider credentials during software-only acceptance.

All 56 focused tests passed, including actual Ansible flow fixtures in both native
modes, configuration-only retry without reprovisioning, refused unsafe requests,
authentication deferral and versioned shutdown/retirement selection. Four syntax
checks and offline production lint passed with the existing certified collection;
no dependency requirement changed. These checks do not claim live complete
installation or provider access. Current retries require an explicit selected
profile refresh when canonical policy changed, and complete disposal also needs
the shared exact-guest policy/inventory cleanup before its live test.

## Verify both minimal upstream guest profiles through the source template

Public implementation: `7646b0a`; live-verified source revision: `32c7f9e`;
companion configuration: `3281e04`.

The existing source recovery template successfully provisioned and verified both
requested profiles: 1 CPU/2 GiB/10 GiB and 4 cores/4 GiB/20 GiB. Native hypervisor
readback independently confirmed running state, exact resource allocation and
distinct guest identities. Both authenticated SSH hops, sudo and root-filesystem
checks passed. Package updates remained disabled for these isolated minimal
guests; neither the source image nor the existing isolation policy was changed.
Protected artifacts supply public provenance to the caller's existing encrypted
allocation record rather than introducing another resource store. Container
runtime and MCP setup remain separate from this verified Linux provisioning.

## Read recovery guest login from the existing encrypted environment

Implementation: `7646b0a`; companion configuration: `3281e04`.

Recovery launches now carry only the complete nonsecret image/network/pin/policy
mapping in `linux_vm_recovery`. The existing encrypted environment snapshot is
the sole guest-login source. Both plays use the existing configuration loader's
namespace support and explicitly merge the declared recovery fields after each
load. Credential overrides and incomplete routing inputs fail before remote work.
Ordinary generic deployments retain their previous interface and behavior.

The optional source template keeps its ID and three existing credentials; saved
empty recovery/name inputs replace the earlier provisioning override. No custom
decryption adapter, credential type or additional job is required. Standalone
upstream guests select the local datasource for predictable first boot.

The updated contract passed 40 focused tests, including both actual encrypted
configuration loads and credential-override refusal; 17-file production lint
also passed. Live guest verification is recorded separately.

## Maintain recovery provisioning as optional source-side CaC

Private configuration implementation: `db61f52` in the companion repository.

The new recovery utility uses this project's existing generic Linux playbook but
requires separately owned recovery inventory and credentials. Its desired
configuration follows the companion's existing optional-maintenance data pattern,
which preserves the seven ordinary Assistant templates and unrelated targets.
Explicit application uses the existing CoP label/template roles. Empty saved
provisioning/name values reject missing input before legacy snapshot defaults
can apply; an empty Job Template limit keeps second-play guest verification.

## Reuse the generic provisioner for isolated upstream-image guests

Implementation: `7a58966`.

The owner requested small AAP-free demo guests sharing an existing deployment
number. The existing generic Linux playbook remains the provisioning entry point,
with separate resource inputs for each guest. An optional recovery configuration
now verifies the independently selected hypervisor and its existing isolation
policy, prepares unique identity/access offline, and authenticates both SSH hops.
This prevents overlapping private networks from selecting a different guest.

The captured reference uses q35, host-passthrough CPU and virtio devices, which
are retained for recovery guests with explicit core topology. Disk-size guards
protect the upstream image. Minimal isolated guests explicitly skip RHSM/package
updates; the existing default update behavior remains. Public provenance stays
in the native domain description and job artifacts for the caller's encrypted
allocation record and exact later decommissioning. No separate provisioner,
credential type, allocation store or application installation was introduced.

Validation covered 38 focused checks, including real Ansible identity refusal,
inline-Vault passwords and private bootstrap-file cleanup on success/failure;
playbook syntax and 16-file production lint passed. Live deployment is recorded
separately after the newly allocated destination is available. Existing production
Job Template credential assignments and the source VM were not changed.

## Check unfinished background work every ten minutes

Documentation: `11c0367`.

The user refined notification-driven monitoring with a ten-minute health check for
unfinished agents that may be blocked, deferred, stalled or need resuming. Results
and blockers are still shared promptly when reported. Explicit holds and completed
tasks must remain undisturbed; the old fixed 20-second polling rule stays removed.

## Prefer background completion notifications over fixed polling

Documentation: `cd4dcd3`.

The user removed fixed 20-second subagent polling because completion is already
reported automatically and repeated checks add processing overhead. Background
agents now report by notification; status checks remain available for blockers
or missing notifications. External jobs without notifications still require
appropriately spaced checks and verified outcomes.

## Hold task-specific model selection while retaining its priority

Documentation: `ebbe5cf`.

The user put cost- and quality-based task-specific model selection on hold,
but explicitly retained its priority when resumed. No model-selection behavior
or runtime configuration changed.

## Continue the current communication route while evaluating alternatives

Documentation: `0bcd6ba`.

The user explicitly retained agents-connector with tmux as the active development
route and requested a pending review and decision covering the current design,
acpx with a replacement coordinator, and their combination. TODO contains the
comparison, limitations and recommendation: verify the existing route first and,
if reliability remains inadequate, trial structured delivery with the existing
broker before deciding on migration. This records a review plan, not acceptance
of ACP/acpx or a replacement architecture. No runtime changes or new deployment
automation are introduced by the documentation.

## Initial project setup

Implementation: `816a95bee82f6e57ce24332d201dbe066a7af430`.

The user chose a new private repository rather than adding this project to an
existing private repository. Privacy does not replace encryption: all sensitive
and environment-specific configuration must use Ansible Vault with the existing
workspace password file. The password file remains outside Git. An encrypted
configuration file and documented Vault commands establish this convention.

Ansible's local temporary directory is configured under `/tmp` because the
default home-directory location is read-only in the development environment.
Encryption and decryption were verified without displaying decrypted contents.

Application requirements and tooling remain undecided. Existing golden-image
Linux provisioning is the planned basis for the first VM, with a separate AAP
job template to avoid changing another project's deployment settings. The user
specified two vCPUs and 4 GiB RAM. A 40 GiB disk is an initial implementation
assumption, not an explicit user requirement. Provisioning has not run yet.

## Generic Linux VM provisioning

Implementation: `5617a579d7835c5682ea2b4e9b6ab840408a5291`.

The user requested a reusable job template named Generic Linux VM Deployment.
The existing AAP-specific golden-image playbook was adapted into this private
project with configurable names and resource sizes. It uses the existing image
and encrypted environment configuration rather than the older deployment
playbook's hard-coded guest passwords. The source playbook remains unchanged.

The new playbook refuses existing VMs and disks, rejects shrinking the source
image, resets cloned machine identity and host keys, finds DHCP leases by MAC,
and verifies authenticated guest access and requested resources. Failed runs
preserve resources for investigation rather than automatically deleting them.
Filesystem growth is deliberately left for a later guest configuration step;
the current implementation only expands virtual disk capacity.

Environment settings and inherited guest access credentials are Vault encrypted.
Task logging is protected by default. VM results go into controller job artifacts
and should be persisted only in encrypted repository files.

Validation: Ansible syntax checking, four input-validation tests, Vault decryption
without displaying plaintext, and Git whitespace checking passed. The installed
ansible-lint entry point cannot import Ansible because it uses a different Python
version; no dependencies were installed to repair that environment.

AAP currently has no GitHub source-control credential for private repositories.
Creating the controller project and template, and deploying the VM, remain pending
the user's choice of how to grant the controller private repository access.

## Clean generic VM clones

Implementation: `0b9a8f691022fec65743bca636582653d9252a31`.

The user requested removal of the pre-staged AAP installer and unnecessary clutter.
Read-only image inspection through AAP confirmed roughly 3.8 GiB of installer
content, a dedicated AAP service account with lingering enabled, no DNF cache,
and no installed Ansible or Podman packages or system container storage.
The user explicitly allowed AAP ad hoc commands for this inspection only.

Cleanup runs inside the cloned disk before boot. It removes installer artifacts,
the dedicated AAP account and its home, associated lingering and sudo entry,
package caches, shell histories, and logs. It preserves the automation access
account and leaves the shared golden image untouched. Account validation runs
before deletion; protected-account tests confirm that no deletion is attempted
for root, the automation user, or another UID-zero identity.

Ansible syntax checking, Vault decryption, whitespace checking, and all seven
input-validation and cleanup-guard tests passed. Live deployment remains pending.

## Fully update each guest after boot

Implementation: `970a16c5994f082edb3fa1b5373524c93c66946c`.

The user requested a complete DNF update after the VM starts. Guest configuration
uses the existing encrypted RHEL activation key if registration is needed,
enables BaseOS and AppStream, updates all installed packages, and reboots after
package changes. It reconnects and requires a fresh DNF update check to report
no remaining updates before publishing success, including the running kernel.

The guest configuration stage can be rerun with the same VM name and the
guest_config tag. This rediscovers the existing guest without repeating cloning,
disk resizing, or offline cleanup. The controller template must accept job tags
and avoid a host limit that excludes the dynamically added guest.

Syntax checking and all seven tests passed. Registration, updating, rebooting,
and the final update check still require validation on the deployed VM.

The user approved a GitHub token restricted to this repository. GitHub's
fine-grained token creation requires the user's signed-in browser; the existing
workspace credential has broader access and is not reused for the controller.
The private project sync and VM deployment remain pending a Source Control
credential in AAP with read-only access to this repository.

## Private repository sync and deployment access status

Implementation: `bc57da2cbb689c8028d0f92861faaddb53da85f5`.

The user supplied the repository-scoped GitHub token, which was stored in AAP's
encrypted credential store without adding it to repository files. The private
controller project synchronized successfully. The user confirmed the proposed
VM hostname; that environment-specific value stays in Vault.

Before deployment, the AAP MCP service rejected its configured bearer token as
invalid or expired. The configured token matches the original connection source,
so a stale local copy was ruled out; the exact reason for rejection is unresolved.
Job-template creation remains unconfirmed and no VM deployment has been launched.
The README and encrypted controller references record this state without exposing
secrets. Authentication must be restored before controller work can continue.

## Keep the current GitHub token lifetime

Related configuration commit: `bc57da2cbb689c8028d0f92861faaddb53da85f5`.

The user decided to leave the repository-scoped GitHub token and its current
expiration unchanged. Renew or replace it on demand when repository access
requires it, and update the corresponding AAP Source Control credential at that
time. No token rotation or expiration change is being made now. This decision
does not resolve the separate AAP MCP authentication failure.


## Restore controller access and recover the first deployment

The user confirmed that hypervisor memory starvation caused the controller
outage. Controller access recovered without changing the configured AAP token.
The earlier token-expiration explanation was an unconfirmed hypothesis, not the
established cause. The requested generic job template was created with the
existing hypervisor and Vault credentials and the private project.

Implementation: `1c696d38c0c5fb16cdca06c1fcca3eff17c26464` and
`0d708036bd5b21e2fd27abbf6fb38dfe0a5ab301`.

The first deployment preserved its cloned disk when offline identity reset
failed because the image lacked the legacy D-Bus directory. Recovery now
requires that no VM is defined for that disk, resumes customization without
repeating the copy or cleanup, and creates the missing directory before linking
the machine identity. A regression test verifies reset and repeated execution.
Temporary identity diagnostics remain disabled by default.

## Verify guest resources and resume guest configuration

Implementation: `d9ec3f165b760487551ba27d3a54194f37d278dc`,
`4d3b9b71d1ed8046ffd52d3b17f42ec0c0bff341`, and
`643f751f2e1c1ca0b4b576a21f39f146b64b62f9`.

Authenticated access succeeded after boot. The initial memory assertion was
too strict for the guest's usable memory; the user accepted the small difference.
Verification now confirms the requested allocation in libvirt and accounts for
kernel crash-recovery reservation when checking guest-visible RAM. Basic
verification diagnostics are optional and disabled by default, and credentials
remain protected. A filesystem inspection failure was corrected by keeping the
comma-separated output columns in one command argument.

Guest configuration was resumed against the existing VM, avoiding a second
clone. Linux identity, requested CPUs and allocation, installer cleanup, and
removal of the unused AAP account passed verification. RHEL registration and the
full DNF update succeeded. The guest rebooted, reconnected, and passed the final
check with no pending package updates. The deployment job completed successfully.
All eight local tests passed. Environment-specific controller and guest details
remain encrypted rather than appearing in this history.

## Reproduce lasting configuration through separate roles

Implementation: `4dff22eff68cb5d03fdf3d67b4b9ce1da63c0c01`.

The user authorized direct SSH access with sudo for work on the project VM.
Every lasting design or configuration change must be documented and represented
in Ansible roles called by the playbook, committed and pushed to this private
repository. The decision history records final decisions rather than individual
interim steps, experiments, or retries. Project instructions preserve this rule
for subsequent work; credentials and environment-specific configuration remain
Vault encrypted.

The existing deployment was reorganized into separate roles for VM provisioning,
guest verification, and RHEL registration and updates. Cleanup templates and
identity-reset files belong to the provisioning role, and the playbook calls the
roles in order. Existing recovery tags and protected logging remain available.
No live VM configuration was changed by this refactoring. Syntax checking, all
eight tests, and guest-configuration task selection passed.

## Delegate settled decisions to a background implementation agent

Implementation: `2fe0ba1df59d477be2081e1184856b4756d59a9e`.

The user chose one reusable background subagent to keep the main conversation
focused on building and design. Settled decisions are handed off sequentially
for configuration changes, separate Ansible roles, documentation, validation,
commits, and pushes. Sequential handoffs avoid conflicting repository edits and
concurrent VM configuration changes while independent design discussion continues.

A design agreement is explicitly implementation pending until the agent reports
the result implemented and verified. Dependent work waits for that result.
Completion notices remain brief; blockers requiring decisions or approval return
to the main conversation. Background execution retains existing security,
monitoring, validation, and approval requirements. This change documents the
workflow only and does not change the VM or require additional infrastructure.

## Establish trusted container host preflight

Implementation: `e761de2190c75ab896fe6c4684dc0f9ae238a847`.

The user authorized a rootless Podman foundation with native Claude Code, Codex
CLI, Mistral Vibe, and Gemini CLI harnesses. Content preparation is in progress;
image builds and live validation are not complete. Roles remain configurable,
with participant responsibility metadata but no communication capability or
shared credentials. Provider authentication remains an operator step.

A separate read-only Ansible preflight role obtains the guest SSH public key,
root filesystem capacity, storage layout, and installed packages through the
existing authenticated AAP path. This establishes agent-side host trust without
trusting an unauthenticated key scan, and checks that the filesystem has enough
capacity before container builds. The preflight does not install or update
packages. Environment-specific results stay in protected controller artifacts
and encrypted configuration.

## Build reusable native assistant containers with certified Podman

Implementation: `15fc0046de7bedc0134d24f69f32e1a25ca84130`.

The user chose Podman and native Claude Code, Codex CLI, Mistral Vibe, and Gemini
CLI harnesses, reusable across independently configured roles and instances.
Separate Ansible roles configure the rootless host and build the four images.
Certified Automation Hub content was verified as `redhat.rhel_system_roles`
1.120.5, whose Podman role and image module provide the required supported
operations. The certified archive checksum was verified before local use;
community Podman content was not substituted. CLI versions and base image
digests are pinned, and normal reruns preserve completed image builds.

A dedicated password-locked account has no sudo access. Its user manager delegates
only the CPU, memory, and process controllers needed to enforce container limits.
Instances use an unprivileged process, read-only image filesystem, dropped
capabilities, no new privileges, and separate persistent homes and workspaces.
Only those instance directories are mounted. No engine socket, broad host mount,
shared provider credentials, or agent sudo access is provided. Filesystem capacity
was sufficient, so guest storage was not expanded. The user explicitly allowed
trusting this fresh demo guest for initial SSH access; subsequent connections
require the recorded key, whose public value is retained encrypted.

All four images were built on the guest. Offline native version/help checks,
actual root mount protections, zero effective capabilities, no-new-privileges,
kernel-enforced limits, and persistent state isolation across two instances per
flavour passed. All fifteen local tests and playbook syntax checks passed.
Provider authentication and model-session verification remain operator setup;
no inference, paid API use, external messaging, or session-credential copying
occurred. Runtime account and verified deployment metadata remain Vault encrypted.

## Keep observer roles outside worker-visible collaboration context

Implementation: `15fc0046de7bedc0134d24f69f32e1a25ca84130`.

Working roles know the responsibilities of their collaborating participants,
without gaining access to their data, credentials, or restricted contexts. The
user decided that working agents must not be told about the observer/evaluator.
Operator-provided roster entries therefore carry explicit worker visibility;
hidden entries are excluded from native worker instructions and the source roster
is not mounted. Evaluation instructions and reports remain outside worker-readable
communications. Tests verify that hidden observer metadata is not rendered.
No production roster or provider-role assignment is hardcoded.

## Record the next communication and connector architecture

Design documentation: `15fc0046de7bedc0134d24f69f32e1a25ca84130`.

The accepted next design uses SQLite for central discussions, handoffs, verified
outcomes, and connector execution audit. Summarizing and orchestration remain
separate responsibilities. One observer initially produces distinct output and
design reports, privately evaluating quality and recommending only significant,
evidenced workflow or design improvements. Benefits and complexity or cost must
be considered; retaining the current design is a valid outcome. Recommendations
do not automatically reassign roles or implement changes.

Agent containers and local listeners should remain available without model calls
while idle. Relevant addressed events may invoke native harnesses or resume saved
sessions, subject to verifying each harness's support. Bounded rounds and completion
signals prevent discussion loops. The observer may privately recommend stopping
unproductive discussions; the orchestrator pauses or closes the thread, cancels
queued discussion responses, and gives a truthful stop instruction. Containers and
unrelated implementation work continue. Unfinished questions are retained and
reopening requires an explicit orchestrator or user decision. Exhausted subscription
allowances pause work without automatic paid API fallback.

Two distinct Claude Code connector roles separate private and corporate credentials,
contexts, and scoped tools. General shell and unrelated tools are disabled for these
roles. Reads come first; later writes require approval enforced by the tool layer.
The orchestrator routes routine work, implementation of settled designs, or debate
followed by implementation when ambiguity or tradeoffs warrant discussion.

Every connector action requires an audit of actual tool attempts and results,
including account boundary, task/thread/correlation IDs, typed action, timestamps,
status, error code, item count, and applicable write approval. Retries retain a
logical operation ID. Complete resource content and secrets are excluded by default;
sensitive resource identifiers stay in protected runtime storage. Completing a task
preserves its history rather than deleting it.

These central services, listeners, observer reports, connectors, audit adapters,
and allowance controls are documented design agreements awaiting implementation.
The container foundation does not deploy them.

## Require attachable native sessions and event-driven delivery

Design documentation: `723e00aac76755330cde6e60a2ab347b59ea0a06`.

The user requires native harness sessions in tmux inside continuously running
rootless Podman containers, so the operator can attach. This is a TODO rather
than deployed functionality: current foundation commands remain short-lived.

Prefer existing messaging/listener software over developing a new service. Timed
inbox polling is rejected. Addressed events must reach the existing running
harness through a supported inbound interface; being an MCP tool client alone
does not prove idle-session input support. Validate native capabilities for all
four harnesses before selecting a transport. If tmux wake is used, submit only a
fixed notification and keep message content in authenticated MCP delivery.

No messaging candidate, persistent session deployment, or polling implementation
is selected by this decision. Instance isolation and existing access boundaries
remain requirements.

## Set up Agents Connector with native isolated tmux sessions

Implementation: `bbd190028c4dfa3e402b1406388697d8674df6e8`.

The user selected Agents Connector and authorized a dedicated Linux account with
the setup in its home, using the existing Claude Code, Codex and Gemini images
and omitting Vibe. A separate Ansible role/playbook creates the password-locked
rootless account, installs checksum-pinned upstream release 0.1.0, extends the
existing credential-free images with tmux, and enables broker, gateway and container
availability services. Account/home and guest details remain encrypted in Vault.

The stock launcher assumes shared host paths and tmux. A small lifecycle and wake
adapter preserves isolated home/workspace mounts and runs tmux inside continuously
available containers. The stock broker retains SQLite and native MCP/hook message
delivery. Only fixed event notices enter tmux; message bodies stay in authenticated
IPC. No timed inbox polling or new orchestration platform is introduced.

Stock broker IPC also exposes administrative requests. Its socket and database
therefore remain host-private. Per-instance filtered sockets enforce authentication,
message identity and ask/reply ownership while denying administration. No engine
socket, host tmux socket, sudo, provider-credential sharing or broad host mount is
provided to workers. Routing service refresh is independent of container lifetime.

Rough prompts cover visible orchestrator, Codex builder, Claude investigator, Gemini
challenger and summarizer, plus separate inactive observer/evaluator and private
and corporate connector profiles. Worker instructions list only collaboration
roles. Hidden profiles are not registered or mounted in worker containers. Observer
transcript/private reporting and connector scoped tools/credentials/audit adapters
remain pending; their prompt text does not implement these controls. Automated
orchestration, discussion-stop enforcement and allowance handling remain pending.

All nineteen local tests and Ansible syntax checks passed. Live offline validation
passed native version/help, inside-container tmux, enforced isolation, identity and
administration denial, SQLite persistence, all three stock hook formats, urgent
message/question fixed-only wake and busy suppression after cooldown expiry. Five
containers and all three enabled user services were verified running. Successful
checks remove their synthetic fixture messages. Disk capacity remained sufficient.

Native provider authentication and model sessions are not configured or launched.
Operator login, explicit native session launch and Codex hook approval remain
necessary. The setup performs no paid inference or external connector action.

## Control the connector group through a user target

Implementation: `b1852f91cbc4c8b4843687c0fd81f8df75b71d59`.

The user chose `assistant-connector.target` for one start/stop/restart control.
Only this target is enabled for the lingering user manager's startup. It requires
the existing broker, gateway and container services, with dependency ordering and
service `PartOf` relationships propagating group stop/restart. Individual services
are disabled for independent boot startup; no synthetic master service is created.

The container service explicitly stops only the five named worker containers and
clears launch markers. Persistent native homes, authentication state, workspaces
and SQLite remain. Starting stopped containers restores tmux shells if needed;
model sessions are not automatically launched or resumed. Routing-service refresh
remains independent of container lifetime. Target stop can return while ordered
child stop jobs finish, so lifecycle verification waits for actual service states.

The opt-in lifecycle check refuses native login/model processes or launched work.
It verified all services inactive and containers stopped, then successful start
and restart with tmux and unchanged SQLite/persistent data. The final Ansible run
passed without configuration changes, and all nineteen local tests passed. Final
inspection confirmed only the target enabled, all four units active and all five
containers running. Authentication and live model sessions remain pending.

## Scope native logins and provide all eight role containers

Implementation: `508cd85fdcf11b016ef8b58a13dcc2f27a977c83`.

The user requested actual native CLI installations in five separate home directories:
work and private Claude accounts, Codex, Gemini and Mistral. Each directory has
its own simple login command and contains its installation, configuration,
credentials, caches, sessions and temporary files. The separate native-auth
Ansible role reproduces these installations without global host CLI packages.
A pinned official portable Python runtime makes the Mistral installation
compatible with the guest operating system. Gemini uses its native Google
sign-in flow rather than requiring a cloud SDK.

Explicit role launch copies only missing provider authentication files from the
matching account boundary, preserving independent role configuration and existing
refreshed credentials. Authentication is operator-controlled: automation neither
authenticates nor invokes models, and does not promise automatic token refresh
synchronization between separate native homes.

All eight role containers now remain available with inside-container tmux. Five
collaboration roles use the worker broker; the hidden observer and the private
and corporate connectors remain outside that broker. Connector general tools
are disabled and external connector services remain unconfigured. Mistral is
installed for native use but is not assigned a team role. The existing user target
manages all eight named containers and preserves persistent state.

One editable home prompt file contains all role sections and is preserved on
Ansible reruns. Only the selected section and collaboration roster are rendered
into each native workspace; the full prompt file is never mounted into workers.
The operator control utility supports launch, tmux attach, prompt application
and a live stock-broker event-stream viewer without timed inbox polling.
The observer receives an operator-refreshed read-only transcript snapshot;
private report delivery writes only to the orchestrator workspace. Continuous
evaluation callbacks, automated orchestration and parallel-project creation
remain pending. No create-project command is presented as implemented.

The home operator guide was renamed to README.md at the user's request and
documents actual login, target, role, viewer and prompt commands. All twenty-five
local tests and playbook syntax checks passed. Live offline validation confirmed
eight tmux containers, five scoped native installations, event-stream delivery
and the private observer/report boundary without model calls. A plaintext
repository audit found no environment identifiers or access secrets; native
credentials and operator-edited prompts remain outside Git, and environment
metadata remains Vault-encrypted. VM resources were not changed.

## Create and operate isolated assistant projects

Implementation: `04f1272b9b5649e68815dd59db43c5650b860a7f`.

The user approved a reusable project framework, with each named project under
the runtime home projects directory. The create-project command invokes the
existing stock broker to create its actual SQLite schema and five-worker registry;
it also prepares eight role homes/workspaces and the singular editable
assistant-prompt.md containing the project goal and all role sections. Creation
does not start containers or models, and existing project contents are preserved.
Conservative project-name validation prevents path traversal and symlink projects.

Each project has a separate database, broker, identity-filtered IPC, native homes,
workspaces and container names. Only the selected role prompt plus goal and
permitted collaboration roster enter each container. Vendor installations and
login directories remain outside projects; only missing matching authentication
files are seeded into role homes. Native refresh state is not overwritten.

Start requires saved subscription/OAuth credential format for Claude work/private,
Codex and Gemini before activating any project service, then launches all eight
native harnesses without initial task prompts. This local check does not verify
remote token validity. Native trust/onboarding and hook approvals remain explicit,
and no paid API fallback or security bypass is introduced. Mistral remains
installed but unassigned to a team role.

Per-project systemd targets order broker, gateway and container services. Stop
and restart affect only the named project's processes, preserving its database,
credentials, workspaces and native session files. Restart starts new CLI sessions;
automatic conversation resume is not claimed. Project targets are not enabled
at boot. Legacy default commands remain available, and project names matching
role names cannot accidentally route a stop to the default group.

The hidden observer and private/corporate connector roles remain outside worker
brokers. Observer transcript refresh/private report delivery remain manual.
Connector general tools remain disabled; external tools, automated orchestration
and continuous evaluation are not implemented by this framework. The home
README and repository documentation describe actual project commands and limits.

Thirty-one local tests, Ansible syntax and the final deployment passed. Live
validation created two disposable stock-schema projects, checked missing-auth
refusal in an isolated home, started eight explicitly dummy harnesses per project,
verified event-stream delivery, project-specific stop/restart and retained SQLite,
and removed only its own fixtures. No provider authentication or model request
was performed; authenticated native-session startup remains to be exercised by
the operator. The original eight containers remained running. An audit of
sixty-three plaintext repository files found no environment identifiers/access
secrets; environment metadata remains Vault-encrypted. VM resources were unchanged.

## Retire the redundant original runtime

Implementation: `4aba22d3df3bf518d5ccebaffe56afa698b01967`.

The user approved retiring the original non-project group now that the named
project framework provides the intended lifecycle. A separate retirement role
stops/disables/removes only its original non-instance target and three services,
and removes exactly the eight original container definitions. Their bind-mounted
profile homes, authentication state, prompt defaults and SQLite data are retained.
Project instance templates, native installations and actual project data are
untouched. The foundation role no longer recreates or starts the retired group
on subsequent Ansible runs.

Operator commands require a project name and refuse no-project operations with
a helpful message. There is no all-projects master target. The runtime home
README starts with the short create/edit/start/attach workflow and contains only
the current project lifecycle instructions. New projects reuse the retained
profile specifications and editable prompt defaults, not the original database
or native credential homes.

Preflight found only idle shell/tmux processes in the original containers.
Thirty-two local tests, Ansible syntax and retirement deployment passed. Live
checks confirmed original units not found, original container definitions absent,
saved data retained, project creation/prompt routing still functional, and
no-project stop refused. Only the disposable creation-check project was removed;
no real project or provider session was started or changed. The previously
verified project instance templates and lifecycle were preserved. A plaintext
audit of sixty-four repository files found no environment identifiers/access
secrets, and runtime metadata remains Vault-encrypted.

## Share project artifacts while retaining private role context

Implementation: `79f748666b30bdcdd861896ac7bb7217f9f359a2`.

The user requested a shared project workspace. Creation now prepares a project
workspace directory, mounted at /workspace/shared in role containers. All seven
working roles receive read/write artifact access; the observer receives read-only
access. Native homes, credentials, role instructions and full prompt/account
contexts remain separate. Connector tools stay disabled and prompts permit
publication only of explicitly authorized project results. Codex uses its native
workspace-write sandbox with on-request approval, without bypassing approvals.
Agents coordinate file/task ownership through the orchestrator rather than a new
custom locking mechanism.

The separate project_workspace Ansible role adds missing directories without
modifying existing contents. Active containers are preserved; their new mounts
are applied on a normal project stop/start. Only stopped definitions with differing
mounts are rebuilt, retaining all bind-mounted state. The home README and project
documentation explain both host and container paths and this migration behavior.

Thirty-four local tests, playbook syntax and deployment passed. Live disposable
project checks verified all seven writer roles, cross-role artifact reads, observer
read success/write denial, private-context separation, project isolation, event
streaming and persistent database/lifecycle behavior using dummy harnesses only.
Fixtures were removed; no provider authentication or model requests were made.
A plaintext audit of sixty-five repository files found no environment identifiers
or access secrets, and metadata remains Vault-encrypted. No dependencies, images
or VM resources were changed.

Work Claude is intended to use Vertex AI, while the current authentication/preflight
layer supports OAuth files. The guide marks Vertex configuration pending and does
not recommend work OAuth login. Real project startup requires the selected work
backend; the shared-workspace validation does not claim authenticated model startup.

## Isolated work/private native authentication and initial release boundary

The user chose work and private profiles for all four native harness vendors. Each profile keeps its own installation, configuration and authentication state; existing personal data is migrated without importing it into work contexts. Work Claude and Gemini use Vertex ADC, while private Gemini uses Google OAuth and private Claude uses its supported account plan. Native login outcomes distinguish local credential evidence from model entitlement. Explicit local clearing preserves unrelated settings and refuses active use. Personal Gemini restricts its native authentication choice to OAuth so the API-key dialog cannot accept an OAuth verification code. Concurrent profile login refuses existing native sessions rather than stopping user work. Google Cloud SDK installation remains approval-gated; Mistral team integration remains future work. Implementation: `251eb3b`.

At the user's explicit request, release `v0.0.1` was tagged and published from existing committed baseline `d49c400f3268f7a509d5f27a020a8b90bebe9c50` before these pending changes were committed. Subsequent feature commits increment minor versions, and fixes/documentation commits increment patch versions; release notes record each version. This preserves the published baseline rather than representing uncommitted development VM changes as its content.

## Selectable environment profiles and authoritative project assignments

The user chose one environment per Linux user, with eight available work/private profiles and enablement recorded in a strict non-secret home-level JSON file. Separate home-level project configs own role-to-profile assignments; project prompt files retain only goals and role prose. This avoids conflicting editable account settings and keeps unsupported or disabled assignments actionable before startup. Native state is separated per account and live account replacement is refused, preventing stale credentials from another context. Existing data and disabled profiles are preserved. Current roles retain their native adapter; Mistral team participation remains a required future upstream integration.

The user requested concise home and repository README.TLDR guides alongside the full guide, and protected bounded environment metadata for diagnostics. Metadata excludes authentication values, conversations, prompts, databases and raw CLI output; manual exports contain only prescribed fields/files. Backlog items distinguish required custom roles/Mistral integration from optional custom account contexts and multiple environments. Implementation: `5af65c8`.

The personal Gemini OAuth input stage was verified without submitting authentication or model input. The user then encountered a provider restriction rejecting this native client for individuals. This is an access limitation, not authorization to alter client identity or switch to paid API authentication. Work Vertex access remains a separate setup path.

## Recognizable login status messages

The user requested the exact `[AC-Agents]:` prefix for wrapper-owned login outcomes, clear confirmations and errors so these messages are distinguishable from native provider output. The native providers retain their own output, and local credential evidence still does not imply model access. Atomic helper updates preserve active login processes and existing credentials. Implementation: `657e0b1`.

## Actionable login follow-up guidance

The user requested useful next steps after each wrapper login result. Guidance distinguishes local saved evidence from model access and points to provider-specific prerequisites or retirement limitations. It does not launch model checks, switch to paid APIs or erase credentials. Native Vibe authentication storage was checked against the installed source before advising a retry. Implementation: `1178ae1`.

## Operator-owned deployment and primary target diagnostics

The user chose a fresh deployment path that does not grant this coding agent destination access. An operator-owned external Vault provides connection settings; the complete role chain supports both local connections and SSH destinations without developer-specific account/image/Vault dependencies. No provider authentication or inference occurs during installation. Protected target environment logs are primary; controller metadata covers preconnection failures and can be replayed later. Only prescribed, validated metadata is exported, excluding raw output, credentials, prompts and conversations. Fresh-VM end-to-end deployment remains untested; local/SSH fixtures, failure/export tests and syntax checks establish the current validation boundary. The version helper follows feature-minor and fix/documentation-patch increments, while formal releases also require pushed annotated tags and published GitHub notes. Implementation: `0233adf`.

## Headless Vibe browser authorization

Installed Vibe 2.26.0 stops its authorization worker when a GUI browser cannot open, before native polling begins, while retaining the generated link and later waiting-step text. The user can complete that link in a browser but the stopped worker cannot receive the result. A profile-local supported Python browser handoff reports successful handoff so native polling, expiry and PKCE exchange continue unchanged; it does not read authorization codes or bypass authentication. Native fake-gateway validation confirmed the difference without network/model calls. Session guards recognize rewritten native process titles and preserve active user work. Implementation: `6917426`.

## Full root capacity for fresh 20 GiB clones

The user chose 20 GiB as the default cloned disk capacity for future Linux VM provisioning, with automatic growth of the existing direct last GPT root partition and XFS filesystem. The golden image retains a small filesystem, so virtual resizing alone leaves capacity unused. A separate root-growth role provides protected partition-table backups, partition-identity checks and idempotence. The existing VM had already completed an explicitly authorized 50 GiB expansion and is preserved without shrinking or another reboot. No separate additional-disk resize feature is retained. An unchanged guest-role rerun validates current idempotence, while a fresh 20 GiB end-to-end VM deployment remains untested. Implementation: `4ebdd7d`.

## Approved scoped Google Cloud SDK for work Vertex login

The user approved the required SDK dependency. Google Cloud CLI 588.0.0 is installed within the two work profiles, with independent configuration and ADC paths and only immutable program assets reused. Work login guides operator-selected project, location and enabled model IDs without enabling cloud APIs, altering billing or making model requests. The versioned archive pin was corrected by verifying its full payload against the official rolling archive and published digest; different tarball packaging must not share an assumed checksum. Installed release checks and owned archive cleanup make the installation repeatable. Native Gemini selects Vertex only after scoped ADC completion while preserving unrelated settings. User authentication and model entitlement are not inferred from installation. Implementation: `2bd04aa`.

## Fresh complete installation through normal AAP jobs

The user requested a separate fresh VM as an end-to-end automation test, with all target changes performed by normal AAP job templates rather than ad-hoc commands or manual SSH. A separate encrypted definition protects the existing deployment. The new playbook uses the discovered guest for root growth, complete updates and the full native environment role chain, then exercises disposable dummy-harness project isolation without authentication or model calls. Configuration-only recovery uses a vaulted guest address and skips successful provisioning. Installed metadata can use the AAP project revision. At this commit, syntax is verified and the actual deployment remains pending. Implementation: `583065f`.

## Explain full Vertex model identifiers at login

The operator encountered unclear rejection of display names and aliases. Model prompts now show a complete Vertex identifier and explain invalid input while keeping project/location entitlement unverified. This improves guided login without cloud lookups, model calls or changes to existing sessions. Seven scoped regression tests pass. Implementation: `218a799`.

## Explicit Vault password configuration

The checkout-relative password setting resolved to an unrelated missing path under AAP even though its attached Vault credential worked. Tracked configuration now delegates Vault access to explicit operator input or AAP credential injection, avoiding developer workspace assumptions. Syntax and portable deployment tests pass. Implementation: `9000692`.

## Prefer suitable Ansible and certified content

The user chose Ansible for clear deployment/configuration tasks and an obviously suitable certified collection when available, while avoiding complexity added merely to force a collection. Runtime CLI/authentication/router application logic remains code installed by Ansible. Deployment-helper review follows blocking fixes. Developing project-specific Ansible modules and packaging a collection is an exploratory future item, not current implementation.

## Fresh native launcher bootstrap and safe recovery

The first normal AAP fresh deployment reached native CLI installation after provisioning, full filesystem growth, updates, image builds and broker installation. Its launcher imported a helper that was installed only after version validation, causing the fresh bootstrap to fail. The helper now precedes launcher invocation, and all contexts are checked on recovery to detect incomplete metadata markers. A behavioral regression reproduces missing-helper failure and successful installation without inference. The discovered endpoint remains encrypted and recovery skips provisioning. Implementation: `da703c7`. Separate sudo recovery credentials were corrected in `c721404`. The Ansible/certified-content policy and exploratory collection backlog were recorded in `ead23b7`.

## Practical Ansible good practices and verified fresh deployment

The user requested applicable parts of the Red Hat good-practices guide without unnecessary framework complexity. Role-owned variables and typed/documented interfaces now clarify inputs; explicit escalation, a reboot handler, built-in retention and a single role-instruction template improve maintainability and repeatability. Shared encrypted dictionaries and legacy VM resource aliases remain compatible. Full check-mode and zero-change convergence are not claimed where live builds or disposable verification require mutation. Implementation: `8d82d7f`. Production-profile lint reports no findings and 71 tests pass. Normal AAP configuration recovery job 1376 completed the original fresh bootstrap; job 1380 verified the refactored full role chain, native CLI and SDK versions, full cloned root capacity, and two-project isolation without authentication or inference. The good-practices review records remaining gaps, including controller configuration-as-code and CI, rather than claiming complete compliance.

## Reuse existing quality tools without silent installation

Practical guide adoption now includes one tested quality command shared by local pre-commit configuration and a manually dispatched trusted-runner CI workflow. It runs tests and production-profile lint, preserves failure status, and requires explicit external Vault access without installing dependencies. CI registration and pre-commit installation remain operator choices; no hosted secret or paid platform configuration is introduced. Three behavioral tests cover stopped execution after failure, missing Vault input and test-only execution. Implementation: `c217861`.

## Reusable rules for future sessions

The user requested one comprehensive context document for future assistants. SESSION_RULES.md consolidates explicit working rules and settled boundaries while directing readers to current source, release notes and verified deployment outcomes. It contains no credentials or environment identifiers and does not turn pending capabilities into completion claims. Implementation: `dad99e9`.

## Evaluate APME locally without broadening deployment

The user authorized a pinned isolated APME installation and local OPA container evaluation. Its full-project scan failed certified collection provisioning, so a builtin-only role subset was evaluated separately and coverage limitations were retained. The partial scan reported no remaining policy violations and proposed only value-preserving YAML formatting. No automatic fixes, AI requests, authentication reuse or mandatory gate were introduced. Installation capture and reproducible audit instructions are documented. Implementation: `5a3b61f`.

## Enable only account profiles the operator currently uses

The operator disabled unused work profiles in the current environment while retaining their installations, credentials and project definitions. This is an environment-specific enablement choice, not a removal from the eight-profile catalog or a default restriction for future operators. Existing account state and running work are not erased or silently reassigned.

## Safely replace a disposable deployment test clone

The user explicitly authorized removal of only the second test VM and a fresh third-clone end-to-end deployment. A dedicated normal AAP retirement playbook defaults to read-only preflight, validates the selected disposable naming convention, verifies one exclusive regular clone disk against all other domains, gracefully shuts down the selected guest and checks that the golden image and other domains remain intact. Separate encrypted retirement and fresh definitions prevent accidental reuse of the old recovery address. Safety rejection tests pass and the new role passes production lint. Actual AAP retirement and fresh deployment results are tracked separately after execution. Implementation: `30e99ff`.

## Interpret completed APME checks against the supported deployment

The user authorized all read-only APME scans without repeated approval and relevant fixes after contextual security, compliance and stability assessment. The certified dependency was supplied through upstream proxy conversion/cache using its original SHA256-verified artifact. Full-codebase Native, OPA and Ansible checks completed, followed by optional collection-health and Python auditing. Findings include intentional privileged actions, statically unresolved encrypted inputs and future-version migration warnings; these do not justify blanket rewriting. Optional dependency coverage limits are retained, including the non-PyPI certified wheel and old pip in the disposable scanner environment. No project code defect was selected from this first assessment, and no automatic source edits or AI requests were made. Implementation: `fd8a858`.

## Supported personal Antigravity with scoped native authentication

Implementation: `acd659f` (version 0.10.0).

Personal Gemini moved to the supported official Antigravity native CLI because
Google retired the former personal Gemini CLI client. Keep the existing profile
name and isolate the pinned program, HOME, configuration and authentication there;
Gemini work continues using its native CLI through Vertex. A dedicated Ansible
role downloads the official checksum-verified binary. Existing account data is
not migrated and deployment performs no authentication or model inference.

Current Antigravity deliberately uses file token storage for SSH/container
sessions and can fall back to files when a keyring is unavailable. Consequently
GNOME packages are unnecessary for this selected native workflow. Keep profile
directories 0700 and launcher umask 077, with credentials controlled by the
operator. These local permissions are not encryption at rest and do not protect
against root, sudo or other processes under the same runtime account. Git secrets
remain encrypted independently. No forced keyring bypass was introduced.

Login, local clear and saved-auth reporting use the scoped native wrapper. Saved
credentials do not prove model entitlement. Explicitly reject personal Antigravity
project assignment until an agents-connector adapter is implemented, rather than
claiming its different native protocol works with the existing Gemini ACP adapter.

Validation: 80 local tests passed, production Ansible lint had zero findings,
and targeted Ansible deployment to the original environment succeeded with all
eight native version checks. Read-only Antigravity help/version checks passed;
the personal profile and its Gemini state directory were verified mode 0700.
No login or inference was performed by deployment. Operator authentication and
personal team integration remain separate subsequent verification steps.

## Make Ansible operations easier to read without changing behavior

After the APME assessment, the user requested an end-to-end Ansible readability review that retains relevant practices and functionality. Entry playbooks and roles were reviewed from provisioning through validation. Three shell pipelines now use explicit cmd/executable/chdir mappings; normalized parsed tasks confirm identical commands, conditions and async settings. A repeated internal root-growth result name was simplified and the user module desired state made explicit. No new architecture or role consolidation was introduced. All 80 tests and production lint pass; the APME rescan completes with the three M027 pipeline indicators removed and other contextual limitations preserved. Implementation: `73e2b7d`.

## List existing projects without needing a project argument

The user tried the natural team --list command and requested it after the router incorrectly reported a missing project. The operator router now hands off --list and list-projects before requiring a selected project, including when a project environment variable is present. Listing inspects only valid-name regular project directories with initialization markers, expected files and workspace; it does not open databases, prompts or credentials or start services. Six new tests cover actual installed-router execution, empty/multiple/partial/invalid/symlink cases and authentication isolation. All 86 tests and production lint pass. Targeted Ansible project-framework deployment succeeded on the original VM and both actual listing aliases returned exit zero. Implementation: `99d7695`.

## Make operator help and command errors explicit

The user requested complete team --help and clear invalid-command errors after create NAME produced a misleading missing-project message. The project framework now lists every public command with parameters and brief explanations; the router delegates discovery and environment commands without requiring project or auth state. Unknown commands explicitly identify the invalid action, while valid commands with missing project parameters retain a separate error. No create alias was invented. All 90 tests and production lint pass, including real installed-router checks with and without a project environment. Targeted original-VM project-framework deployment completed successfully before the subsequent deployment pause. Read-only runtime verification confirmed complete help, explicit invalid create and successful listing. Further original-VM deployment is held at the user's request; installed metadata remains the implementation version. Implementation: `04ea09d`.

## Distinguish project prompt sections from inactive examples

The user selected bracket sections such as [Role: Investigator] with # comment lines rather than Markdown role headings. All starter example prose and human guidance are comments, removed before delivery to harnesses in the new format; no fallback activates examples. The shared goal uses [Project]. Authors add their active text or uncomment examples. Each supported role must appear exactly once and receives only its own active section plus the shared goal and existing workspace context. Legacy # Role: files retain their prior interpretation and existing project files are preserved; new projects convert old default-template prose into commented samples. Seven new tests exercise comment exclusion, blank roles, legacy compatibility, aliases, validation and private-observer isolation; all 97 tests and production lint pass and the contextual APME rescan completes. The operator explicitly holds deployment of the new template/parser/generator to the original VM while starting a first team; these changes are committed source only. Implementation: `0b79361`.

## Wait for idle tmux before native harness launch

Implementation: `f0b1fdf`.

The first project launch reached tmux commands before a newly detached Podman
container had finished its idle entrypoint. Restarting that idle container made
tmux immediately available without a model request, supporting a startup race
rather than a persistent permission problem. Launch now waits for readiness for
at most 15 seconds and reports stopped containers or timeouts explicitly. Existing
containers restore a missing session only after PID 1 reaches its idle sleep,
avoiding competing tmux creation. New entrypoints stop on tmux initialization
failure. Five readiness regressions passed, along with all 102 tests and production
Ansible lint with zero failures or warnings.

## Protected editable-prompt migration and parallel implementation

Implementation: `508272a` (0.14.0).

The operator requested converting an already edited project to explicit bracket
sections rather than leaving legacy role headings. Conversion is opt-in through
Ansible, preserves role-specific custom instructions and meaningful heading text,
comments known rough-template guidance, and writes a protected backup before atomic
replacement. It does not restart sessions or alter saved account credentials.
Independent background tasks now run in parallel; shared Git and VM changes remain
coordinated to prevent conflicting writes.

## Human-readable operational diagnostics

Implementation: `062bb5c` (0.15.0).

The operator wanted logs made for humans alongside structured JSON. Runtime events
now have matching readable lines, correlation IDs, protected permissions and bounded
rotation. Known failure guidance is fixed safe text instead of unfiltered native
errors. Deployment transfers provide readable counterparts too. Exports continue to
validate JSON metadata and exclude arbitrary text, credentials and conversation data.
Validation: 106 unit tests passed before commit; focused diagnostic and migration
cases passed; production Ansible lint passed for the affected role and transfer play.

## Verify the guarded lifecycle with a complete fresh AAP run

The guarded retirement design (`30e99ff`) was exercised through read-only preflight job 1389 and removal job 1391. The selected disposable test clone and its exclusive disk were removed while other domain names and the source image were preserved. Fresh deployment job 1394 then completed all roles in one pass without recovery or retries at `9f5b4f4792f931afb13847ac67840035de4b37b2`, version 0.9.1. The run verified full root growth, package updates/reboot, container and host-native clients, the scoped SDK and disposable two-project isolation, without copying provider authentication or invoking models. Later changes are outside this tested snapshot; further deployments remain separately authorized. Detailed results and limitations are recorded in DEPLOYMENT_TEST_RESULTS.md.

## Verified operator prompt and log deployment

Deployment source: `b6648e4` (0.15.2), including prompt migration `508272a`
and readable diagnostics `062bb5c`.

The targeted Ansible project-framework deployment completed successfully with zero
failed or unreachable tasks. The explicitly selected operator-edited project was
converted to eight bracket role sections and has one protected backup; custom
instructions were preserved by migration validation. Live checks verified readable
and JSON log correlation and 0600 file permissions. Authentication files and active
sessions were not changed or restarted. No prompt contents were included in reports.

## Supply Codex process inspection and repair only its failed builder

Implementation: `308d764`.

The real authenticated Codex session exposed a runtime dependency missed by CLI
version checks: its managed app server invokes `ps`. The tmux image extension now
includes `procps`, and image validation executes process inspection in a temporary
container without credentials or networking. The certified image module supports
selected flavour rebuilds. An explicit repair refuses live or non-Codex builder
panes, replaces only the failed builder container and preserves mounted private
state and shared artifacts. No work prompt is supplied on restart.

The targeted original-environment Ansible run rebuilt only Codex, passed image
process inspection and repaired the dead builder: 23 successful tasks, zero
failures. Its actual native process and tmux pane remained alive in three checks
over 10 seconds. All seven sibling container IDs and start times were unchanged.
Four focused repair safety tests passed within the full 110-test suite, and
production Ansible lint passed with zero failures or warnings.

The user also established a stricter storage rule: model authentication material
must never enter Git, even encrypted. Deployment configuration may continue using
Ansible Vault. No new secret manager or credential migration was introduced.

## Restore event wake-up bookkeeping after builder repair

Implementation: `f9ab0b0`.

Final project status inspection found that the image-repair path started the native
builder but omitted the launch marker used by event wake-up. Normal launch callers
create that marker separately. Repair now restores it only after successful native
launch; failure leaves it absent. A guarded marker-only recovery mode verifies a
live Codex pane and restores bookkeeping without image build, container replacement
or native-session restart. Regression coverage includes actual event-routing
behavior with mocked transport rather than marker state alone.

The targeted marker-only Ansible run completed 17 tasks with zero failures. All
eight actual native panes remained alive and had launch markers; all container IDs,
start times and pane PIDs were unchanged. The full 114-test suite and production
Ansible lint passed with zero failures or warnings. No work prompt, model request
or provider credential content was sent to the chat.

## Recognize native Antigravity saved authentication correctly

Implementation: `be17249`.

The operator completed personal Antigravity authorization, but the reporting
wrapper classified it as failed because its detector expected top-level OAuth
fields. A metadata-only inspection of the native 1.3.1 artifact showed that those
fields are stored under a `token` object. The detector now accepts that actual
structure without inspecting identity values or treating local evidence as proof
of remote model access. Newly persisted valid evidence after a TUI interruption
is saved/unverified; cancellation without new evidence and unrelated errors remain
failed/cancelled. Unchanged saved state receives a separate explanation rather
than an unnecessary re-login instruction. Native interruption remains in diagnostic
metadata while a saved-evidence wrapper outcome exits successfully.

Synthetic fixtures cover native shape, malformed artifacts, cancellation, unchanged
evidence and the complete interrupted-wrapper path. All 118 tests and production
Ansible lint passed. A helper-only original-environment deployment completed 13
tasks with zero failures and the installed detector recognized the saved artifact.
Credential contents and permissions were unchanged; all eight live container
identities and native pane PIDs remained unchanged. No sign-in, inference or
credential clearing was performed, and historical diagnostic records were preserved.

## Complete named projects through archive or destroy

Implementation: `bec47a2`.

The user defined two explicit completion operations: both check whether the named
team is running and stop it if necessary; destroy deletes the project and home
assignment config, while archive moves their whole contents into a private
project-archive directory. Retirement checks every named service and container,
handles orphan instances, verifies socket writer quiescence and removes only
stopped project containers. Shared account profiles, images and systemd templates
are retained. Unsafe paths and archive/config collisions fail before shutdown.
Archive moves config into the project before atomic directory rename and rolls
that config placement back if rename fails. Internal links and file modes are
retained. Same-project concurrent lifecycle/edit operations are unsupported and
are explicitly documented. Both actions enter bounded JSON and human diagnostics.

Fifteen behavior regressions and all 133 tests passed; production Ansible lint had
zero failures or warnings. The targeted original-environment deployment completed
33 tasks with zero failures. Installed CLI checks created disposable model-free
projects, verified archive hashes for their full contents and assignment config,
rejected an archive collision, destroyed named fixtures and cleaned them all up.
The existing team had separate logged stop operations before fixture creation;
its unchanged container identities were retained and it was not restarted. No
existing project was archived/destroyed and no model request was performed.

## Include read-only runtime status in project listings

Implementation: `eb25042`.

The user requested project status beside each listed name. Listing now distinguishes
running, starting, stopping, stopped, failed, partial orphan components and unknown
metadata. It checks target/service metadata and, for inactive services, exact named
containers. Query errors remain unknown with an actionable user-bus/Podman access
hint instead of being mistaken for stopped. Listing neither activates services nor
opens project prompts, credentials or SQLite. Running describes target state, not
individual native-pane health or provider entitlement.

Four added category/error regressions and the installed-router tests passed within
all 137 tests; production Ansible lint had zero failures or warnings. Targeted
Ansible deployment completed 33 tasks with zero failures. The installed list command
returned NAME/STATUS columns and reported the independently stopped existing team
as stopped. All eight existing container identities, states and start times were
unchanged by listing, and existing project/config files were retained.

## Move the editable default into the templates directory

Implementation: `622bb30`.

The user requested that the default new-project prompt live in
`~/templates/assistant-prompts.md` rather than the home directory. Project
creation and default prompt helpers now use that canonical path. Migration uses
Ansible built-in file operations: reject symlinks and conflicting destinations,
copy without overwriting, verify unchanged bytes, then remove the legacy source.
Operator edits and existing project prompts remain independent. The directory is
private and the template writable only by its owner. Focused deployment neither
rebuilds images nor starts or restarts teams.

All 141 tests passed, including actual local Ansible migration, idempotence,
conflict preservation and linked-path rejection. The targeted deployment
completed 28 target tasks with no failures. Installed verification confirmed the
old file was absent, the new file retained its exact previous checksum, and the
existing project prompt was unchanged. A disposable model-free project was
created from the moved template and destroyed successfully; no credentials were
read and no inference was performed. The stopped original team was not started.


## Always date archives and forget retired systemd instances

Implementation: `269ba14`.

The user requested a dated directory for every archive, using the operation-start
local time in day/month/two-digit-year/24-hour-hour/minute order. Existing archive
contents are never overwritten or renamed. Both same-minute destinations and an
archive matching the current project name exactly are rejected before shutdown;
the latter recommends changing the project name. Private timestamp metadata
records the operation time. No timestamp suffix is invented to hide a collision.

Retirement disables only named instances, clears their failed state and verifies
that systemd has forgotten all four using nonloading unit-list queries. Files
remain when shutdown, collection or verification fails. Shared templates and
other instances are retained. Config moves roll back on archive failure, while
full-directory moves preserve project files, private role state and internal links.

All 153 tests and production Ansible lint passed. Targeted deployment completed
31 target tasks without failure. Installed disposable checks exercised a failed
unit without authentication or inference, confirmed all four instances unloaded,
verified dated content/config permissions and both collision guards, and cleaned
the fixtures. Shared templates and unrelated container states were unchanged.
The real project was not archived, deleted or started.

## Restore retained archives as dated projects

Implementation: `038b65e` (0.20.0).

The operator chose copying rather than moving archived projects: the full retained
archive remains unchanged and restoration explicitly reports that fact. The dated
archive directory becomes the restored logical project name. Older plain archives
use their recorded archive time or documented directory-mtime fallback. Structured
configuration and generated role instructions are rebased; user-authored prompts,
artifacts, provider state and conversation history are preserved. Stock broker
project session identity is supplied by the new runtime instance, not a stored
project column requiring conversation rewriting.

Restoration enables only its exact target and leaves services stopped. Preflight
rejects destination/configuration conflicts, existing instances or containers,
unsafe links, malformed metadata and invalid broker databases. SQLite validation
uses a private snapshot to avoid changing retained WAL sidecars. Failed publication
or enablement rolls back the new copy and target enablement. Known stale launch
markers, IPC sockets and archive metadata are excluded only from the restored copy.
Shared name validation permits bounded timestamp suffixes and checks actual Unix
socket byte limits before project operations. Re-archiving a restored project first
requires a new logical name because its original retained archive already has the
exact current name.

Validation: all 162 unit tests passed; production Ansible lint reported zero
failures or warnings across the content processed. Live deployment verification
is reported separately after completion.

## Rename project identity without rewriting user content

Implementation: `a1aba43` (0.21.0).

The operator requested a project rename command, including renaming restored
dated project names. `team rename-project OLD NEW` stops and forgets only the
old named runtime, renames the project directory and authoritative home config,
and rebases their structured identity and generated role instructions. Native
account state, the editable prompt, shared artifacts and SQLite conversation
history remain unchanged. The stock broker's session identity is supplied by
the new instance at startup; its stored history needs no blind text replacement.

The new target preserves the old target's persistent/runtime enablement and
stays stopped until explicitly started. Destination path/config/unit/container
conflicts and actual Unix socket limits fail before shutdown. Partial rename,
rendering or target-enable failures roll back retained files and identity where
possible; incomplete rollback is reported instead of overwriting recreated paths.
Same-project lifecycle commands must not run concurrently. Shared images,
provider profiles, systemd templates and other projects remain outside scope.

Validation: 172 tests passed and production Ansible lint reported zero failures
or warnings. The targeted Ansible deployment completed 34 target tasks without
failure. Installed disposable fixtures verified conflict preservation, old/new
config identity, unchanged user content and database bytes, retained native
fixture state, enabled but stopped new target, and human/JSON lifecycle logs.
The fixtures were cleaned; no real project was renamed and no model was invoked.

Rename rollback follow-up: implementation `f319aec` (0.21.2) also handles
unexpected renderer exceptions and terminal interruption, because transactional
protection must cover these failures as well as ordinary filesystem/systemd
errors. The old directory, exact config and generated instructions are restored
and remain stopped. All 11 focused rename tests pass, including both unexpected
error and interruption regression cases; no Ansible content changed in this fix.


## Restore native cache state safely within the existing layout

Implementations: `8e54f02`, `a3b34a0`, `e2802eb`.

A native Codex archive included regenerated launch/control links, a daemon cache
pointer referring to its container home, and a daemon updater socket. Blanket
link rejection prevented restoration. Relative links to ordinary internal targets
are now preserved. Only Codex arg0/control scopes and its exact updater socket
(after a socket-type check) are omitted from the restored copy. Ordinary files
at the updater pathname are preserved. A verified own-release cache pointer is
rewritten to a relative link. Other absolute/external, dangling, cyclic and
special-file links remain rejected; the complete staging tree is checked before
publication and target enablement. Retained archive data is never rewritten.

Installed testing exposed a rewritten-cache-target variable overwriting the
named systemd target; the follow-up separates those values and verifies exact
enable/disable arguments, including failure rollback and legacy archive names.
The initial isolated full suite passed 177 tests and production Ansible lint;
a strengthened full suite passed 178 tests. Final focused checks passed all
13 restore tests, including all 19 observed link shapes, a real Unix updater
socket and preservation of ordinary files.

Pinned old-layout Ansible deployment succeeded without migration. Disposable
installed acceptance verified link rebasing, narrow cache omissions, unchanged
archive digest, enabled-but-stopped target and unchanged other containers; its
fixtures were cleaned. After the final updater-socket correction, the coordinating
agent completed the operator's actual restore and verified its enabled target
and stopped project state. The archive remains retained; no models were started.

## SELinux gateway listener socket identity

Implementation: `264c8d83c9c14f374d2f9b3ebfb248c8ab827c16`.

A native startup hook could not connect even though its private socket inode and
container process had matching MCS mount labels. Sanitized audit metadata showed
a Unix `connectto` denial against the host gateway listener's kernel socket
identity. Linux checks that listener identity separately from the filesystem
inode label; changing file permissions or repeating mount relabeling would not
resolve the cause.

Use the existing policy's permitted container socket identity only when creating
each listener. The host process retains its own identity; the thread-local socket
creation setting is restored immediately before asynchronous or RPC work. Keep
private mount labels, restrictive permissions, and role token checks. Fail closed
if context setup/restoration fails. No custom policy, enforcement exception or
new package is required on the supported host.

An authorized disposable socket probe succeeded from a running container under
enforcing policy and was removed. Eight focused tests cover ordinary IPC exchange,
prior-context restoration, failures, resource cleanup and non-SELinux hosts; the
full 187-test suite and production lint passed. The focused `connector_ipc`
Ansible deployment installed only the routing file and required path facts.
Installed-file checksum matched the implementation; the gateway PID and all eight
running container IDs stayed unchanged.

The installed fix is not yet active in the existing gateway process. Its
container service depends on the gateway, so an unplanned gateway restart could
stop native sessions. Coordinate an explicit `team stop NAME`, followed by
`team start NAME`, with the operator before activating the new listeners.
Successful live hook authentication remains to be verified after activation.

Technical basis: [Linux SELinux Unix stream connection check](https://github.com/torvalds/linux/blob/master/security/selinux/hooks.c)
and the [SELinux socket-context API](https://github.com/SELinuxProject/selinux/blob/main/libselinux/include/selinux/selinux.h).

## Complete shutdown before subsequent start

Implementation: `0e359cbb0391929338d42c80967326d1a7db06b1`.

Stopping only a systemd target could return while its PartOf-dependent services
and containers were still shutting down. An immediate start could then conflict
with remaining stop jobs. Explicitly stop the exact target, broker, gateway and
container service as one blocking request, and verify their states, container
shutdown and listener closure before returning success. Stop preserves target
enablement and project configuration, authentication, prompts and stopped
containers; it does not perform retirement cleanup.

Start checks for pending stop jobs and deactivating services or stopping
containers before submitting its own job. Restart uses completed stop followed
by start. Bounded waits and failed metadata queries report a clear failure rather
than declaring shutdown complete. Status uses the dependent-aware project
summary so an inactive target does not conceal stopping services.

Ten focused regression tests and the full 197-test suite passed, along with
production lint. Disposable real systemd units with delayed stops verified both
completion before return and an immediate start waiting out a queued shutdown.
The same checks passed against the actually installed helper after the focused
`project_control` Ansible deployment. Its installed checksum matched the
implementation, fixture files were removed, and existing running container IDs
stayed unchanged. Only the control file and path facts were installed; no live
team was stopped, no provider was invoked and no installation-layout migration
was deployed.

## Keep Codex updates under deployment control

Implementation: `6e64c58`.

A Codex startup update prompt attempted a global npm update inside a read-only
container and exited on the resulting filesystem error. Disable the documented
`check_for_update_on_startup` option for centrally managed installations rather
than granting installation writes to running agents. Fresh role configs include
the top-level setting; launch arguments enforce it while preserving existing
operator TOML byte-for-byte. The managed native host wrapper uses the same option
so its pinned installation metadata remains consistent. Version updates continue
through Ansible and image rebuilds. Sandbox, approval, MCP and authentication
settings are unchanged.

Three focused regressions check parsed top-level TOML, preservation of existing
configs and effective container launch arguments with existing security flags.
Native wrapper tests check the update override alongside device authentication
and the credential-file store. The full 200-test suite and production lint passed.
These changes are source-only pending coordinated deployment; no native session
was launched or altered by this work.

A separate provider sign-in/401 issue is not solved by this update setting. Saved
credentials and login-status output describe local state, not acceptance of an
actual provider request. Keep operator login and native first-run onboarding
distinct from tool-approval design, and do not bypass access controls.

Technical basis: [official Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).

## Container-owned Codex session lifecycle

Implementation: `2b093ef`.

During authorized startup recovery, normal Codex startup still displayed sign-in
after explicit role authentication, while the installed CLI's supported
`--no-daemon` mode reached the normal prompt after operator hook-trust steps.
The specific upstream shared-server authentication cause remains unproven.

Persist direct mode only for Codex role container launches: a per-role container
and tmux session already own the process lifecycle, so a reused shared background
server is unnecessary in this setup. Retain the native host wrapper's daemon
default. This selects a supported session mode; it does not authenticate users,
trust hooks automatically, bypass sandboxing or change tool approvals.

Launch regression checks include direct mode together with the managed update
setting, workspace-write sandbox and on-request approval policy. Native wrapper
regression checks confirm direct mode does not leak into host launches. All 200
tests and production lint passed. The change remains source-only pending
coordinated deployment; the running builder and other native sessions were not
modified by this implementation.

## Exact Vertex model IDs and first-run onboarding

Documentation: `d734bcc892c5b8e6a0208fbea4167900a1bf5e35`.

A Gemini work role used `gemini-3.1-pro`, which was not a valid provider model ID.
The published Gemini 3.1 Pro ID is `gemini-3.1-pro-preview`; verification against
the [official Google model reference](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-1-pro)
confirmed the suffix. The authorized runtime correction changed only model
selection in the local work profile and its role configuration. Authentication
content was not exported or added to Git. The role subsequently accessed its
inbox after operator session-tool approval.

Keep model choice in local provider configuration instead of hard-coding one
model for every installation. The existing Vertex setup accepts an explicit model
ID and work role launch refreshes `.vertex.json` from that selected profile.
Its syntax check is not a remote model-access test. Runtime guide templates now
explain exact IDs and the difference between saved login and usable model access.

Native first-run screens require per-role operator attention: theme, workspace
trust, hook trust and requested session-tool permissions are distinct from
provider authentication and from the future tool-approval design. Document how
to attach and complete those steps before handing the task to the orchestrator;
do not bypass those controls automatically. Source formatting and production
lint passed. No runtime sessions were changed by this documentation work.


## Keep stock MCP behavior compatible with Gemini JSON promotion

Implementation: `53f8292` (0.21.19).

Read-only probes of the installed stock shim confirmed inbox and peer-list tools
return text content, with no structuredContent field. Its pinned upstream source
returns arrays serialized as text. The installed Gemini 0.63 compliance transport
parses the first JSON text block and unconditionally assigns its value to
structuredContent; Gemini's MCP schema then rejects arrays and scalar values
because structured content must be an object. The initial suspicion of an invalid
stock structured-content array was therefore disproved: the promotion occurs in
the client. See the [MCP structured-content specification](https://modelcontextprotocol.io/specification/2025-06-18/server/tools#structured-content),
[stock shim source](https://github.com/Aldenysq/agents-connector/blob/44c195a6ed9e4df608d9fde30e3d8759fc92b900/src/shim/mod.rs)
and [Gemini transport source](https://github.com/google-gemini/gemini-cli/blob/v0.63.0/packages/core/src/tools/mcp-compliance-transport.ts).

A Gemini-only stdio compatibility adapter wraps successful non-object JSON text
in an object structured-content envelope while retaining original text, IDs and
errors. Arrays use items; other scalars use value. Existing structured content,
objects, notifications and tool definitions remain unchanged. Input bytes and
child exit codes are forwarded; output is bounded and failures never echo payloads.
Claude/Codex keep the direct shim. The stock broker and vendor harnesses remain
unmodified; role authentication and tool approval are not changed.

Ansible reproduces the adapter and Gemini config selection. No active native
session was restarted, no model was invoked and no deployment occurred during
this implementation. A future controlled MCP reconnect remains necessary for
installed acceptance. Validation: all 206 local tests passed, including six new
transport regressions; production Ansible lint passed with zero failures/warnings
across 145 files.


## Apply the MCP compatibility fix without replacing active native sessions

Implementations: `fe4d33d` (0.21.21) and `fb27959` (0.21.22).

The focused adapter tag now includes all account/path prerequisites; its model-free
regression verifies file-copy actions without service handlers. A guarded opt-in
Ansible repair updates only the selected existing Gemini collaboration role's
recognized stock MCP command. It preserves model selection, authentication settings,
hooks, other MCP servers and existing broker credentials. Unsafe paths, unknown
commands and non-Gemini roles are refused. An owner-only exact backup is retained,
publication is atomic, and an already wrapped command is unchanged. No provider
authentication file is copied or refreshed.

Two pinned old-layout Ansible deployments completed without failure. The selected
configuration deployment ran 24 target tasks. Read-only checks confirmed all eight
container IDs/start times unchanged, a matching digest for all Gemini settings
except the connector command, and unchanged credential-file metadata. Real broker
checks through the installed adapter returned object structuredContent for an empty
inbox and the five-agent roster, with original array text unchanged, isError false
and exit zero. No model call or native input was sent during these checks.

The running Gemini process still uses its prior stock shim children; a controlled
MCP reconnect remains necessary. A real Gemini read/rollcall roundtrip is therefore
not yet verified. This limitation is explicit rather than treating deployment as
proof of end-to-end completion. The source-only installation-layout branch remains
separate and was not deployed. Validation: all 211 local tests passed and production
Ansible lint reported zero failures/warnings across 148 files.

## Preserve Gemini adapter access during focused live updates

Implementation: `41ff0b1`.

The newly copied adapter initially retained a home-file SELinux type, so an already
running container could not read it. The exact adapter file now uses the same
shared container-readable type as the mounted stock executable; no authentication
directory is relabeled and SELinux enforcement remains unchanged.

The focused Ansible deployment succeeded. The preserved native Gemini conversation
was resumed with its existing model, then successfully read messages and the
roster and posted a reply to its original readiness ask. Broker metadata confirmed
the recipient authored that correlated reply. One-time approvals covered only
those exact tools. This proves native protocol compatibility after manual recovery,
not automatic wake-up, which requires separate verification.

## Verify automatic idle ask delivery after native recovery

Relevant implementation: `41ff0b1`; previous acceptance documentation: `0519d8c`.

After receiving all original rollcall replies, the orchestrator sent one bounded
readiness ask to the idle Gemini role. The stock notification path started that
role without manual input. The exact reply call was approved once, SQLite
confirmed author and ask correlation, and the waiting orchestrator received
the response. Thus the existing idle ask wake path works with native approval.
No claim is made for unattended permission handling, busy-queue recovery or
tell-only wake behavior; those were not exercised.

## Add personal Antigravity to the existing team architecture

Implementation: `301ac88`; credential/stop-state correction: `1c1cb2b`.

The personal Gemini profile uses the official native Antigravity CLI, while its
work counterpart retains Gemini CLI/Vertex. Reusing the existing Gemini container
image with an exact read-only pinned native executable avoids a second image
installation while preserving separate account homes. Native MCP configuration
and lifecycle events are translated to the existing scoped broker and tmux route;
no ACP migration or broad approval policy is introduced. A partial native Stop
remains busy, and context is injected once using a per-role cursor.

Only a missing private native token is seeded. Directory-descriptor traversal
rejects symlinks, exclusive publication prevents replacing refreshed credentials,
and work ADC, API keys and provider settings are not imported. The separate
Ansible verification role runs native help in a networkless rootless container
without credential mounts.

Focused deployment and this native dependency probe passed. All 220 local tests
and production-profile Ansible lint passed. A disposable private role launched
with the saved account but awaits the operator's terms/data-use decision. Thus
actual native model and addressed-wake/reply acceptance are still pending; no
legal consent or data-collection choice is inferred from authentication evidence.
Task-specific model selection remains ON HOLD BUT PRIORITY by explicit decision.

## Role account and model visibility

Implementation: `d636fa0` (0.24.0).

Display the account profile and configured model with each role’s lifecycle state
in `team status NAME`, so operators can distinguish private/work assignments
without inspecting authentication files. Read only allowlisted model configuration
fields; never probe providers or expose unrelated settings. A configured model is
not proof of the actual provider identity, entitlement or an interactive override.
When no explicit model is present, report the unverified harness default rather
than invent a vendor default. Once a role has launched, ignore newer operator
bootstrap defaults that may differ from its isolated running configuration.
Ansible installs the same helper; a dedicated `project_status` tag permits updates
without restarting roles, touching authentication or applying the held directory
layout migration. Validation: 226 unit tests; production Ansible lint passed.

## Color live discussion routing labels

Implementation: `2135750` (0.25.0).

Use a stable color for each sender and recipient label in terminal watch output,
so operators can follow multiple conversations without coloring message content.
The existing stock broker subscription and its privacy scope remain unchanged.
Keep message IDs and available question correlation identifiers. Unknown roles
and worker broadcasts use neutral colors. Escape/control characters cannot
inject terminal styling through labels or message content. Redirected output,
NO_COLOR and TERM=dumb remain plain. The viewer selects its formatting when
started; operators restart only the viewer, never the running project team, to
load an update. A dedicated Ansible connector_watch tag installs the helper
without profile regeneration, container changes, daemon reloads or model calls.
Validation: 232 unit tests passed; production Ansible lint passed.

## Tail-style communication history

Implementation: `2898e4c` (0.26.0).

Make bare watch show the last 50 communication entries and exit. Explicit -f
follows new entries only; an optional -NUMBER selects preceding history, with
-NUMBER -f combining history and live following. Zero is supported; counts are
bounded at 10000 and duplicate/unknown flags fail explicitly. This intentionally
changes the earlier bare-watch live default to the operator’s requested semantics.
Read only project message rows, which already contain tell, ask and reply events;
avoid joining asks/replies and duplicating their communication. Order by message
ID and retain question/reply correlation. For follow, acknowledge the stock
subscription before a read-only SQLite snapshot, then suppress queued entries
already included through that snapshot’s ID boundary. Preserve terminal colors
and existing privacy boundaries. Upstream slow-viewer stream loss remains an
explicit limitation; no timed polling, model calls or agent restarts were added.
Validation: 239 unit tests passed, including snapshot/follow boundary and parser
coverage; production Ansible lint passed.

## High-level project decision feed

Implementation: `1da98f2` (0.27.0).

Provide workspace/DECISIONS.log for tail-followable, brief timestamped accepted
decisions, agreed direction changes and blockers that require user input. The
orchestrator requests updates only at meaningful milestones, and the summarizer
is the sole intended writer. Proposals cannot be presented as accepted outcomes.
Exclude routine progress, repetitive entries, credentials, raw connector content
and hidden/private-role information. No timer-driven inference or quota fallback.

Fresh projects initialize an empty owner-only file; existing projects preserve
its contents. Managed instruction blocks change only orchestrator/summarizer
generated files while retaining user text outside those blocks and the editable
project prompt unchanged. The separate project_decisions Ansible role reproduces
this migration, refuses redirected workspace/log destinations and does not
restart native sessions. Active conversations require an explicit refresh or
normal subsequent launch; editing files alone does not prove live adoption.
Append-only behavior and writer ownership are role instructions, not a changed
filesystem security boundary; shared-workspace permissions remain unchanged.
Validation: 245 unit tests passed, including content preservation, block
idempotence and unsafe path rejection; production Ansible lint passed.

## Confined Codex native sandbox compatibility

Implementation: `2fb935a` (0.28.0).

The native Bubblewrap sandbox could not start inside the original constrained
rootless container on enforcing SELinux. A dedicated Codex-only domain preserves
the relevant standard container permissions, MCS confinement and original outer
controls. Its additional filesystem permissions permit private devpts mounting
and device/tmpfs remounts required by native readonly masking. Those grants apply
to filesystem types, not individual paths or only readonly directions; rootless
namespace and inherited mount locks remain important bounds. The standard
container domain is unchanged. No outside-sandbox tool approval was granted.

Use the already installed certified RHEL system roles module loader instead of
adding development packages. Its module transaction suppresses activation, so an
explicit reload handler and handler flush make the new policy active before
container creation. The separate role intentionally requires the supported
SELinux-enforcing host configuration and existing policy tools.

Actual model-free native sandbox checks passed for ordinary execution and shared
workspace writes. Writes into the writable outer home and protected workspace
metadata directories failed readonly, network creation failed with EPERM, and
outer capabilities remained zero with no-new-privileges, seccomp and MCS active.
A guarded builder-only replacement verified and resumed the exact saved native
conversation; all seven sibling container identities/start times stayed intact.
The original shared checkin completed exactly once and produced a correlated
broker reply after one specific reply approval. No other task was introduced.

Validation: 246 tests passed under Python 3.12, followed by all three focused
container-scope/saved-session guards; production-profile offline ansible-lint
passed with zero findings across 168 files. Ansible policy activation and guarded
builder deployment succeeded. The current conversation returned to its native
prompt. Hidden-role architecture and installation-prefix changes remain separate
source-only work and were not deployed by this fix.


## Flexible watch arguments — 0.28.2

Implementation: `e44327e`. Accept watch options before or after the single project
name, and compact `-NUMBERf`, because users naturally apply familiar tail syntax.
Preserve last-50 snapshot defaults, new-only `-f`, explicit history limits and
zero-history support. Reject duplicate options, unsupported flags and missing or
multiple projects with actionable usage. The existing framed live subscription,
role colors and message privacy remain unchanged. Ansible installs only the CLI
helpers and operator guides; running model sessions need no restart.

Validation: 250 tests passed, including both reported commands and parser failure
cases. Production-profile offline ansible-lint passed across 169 files using the
already available certified collection path.

## Canonical installation root without migrating the running environment

Implementation: `40c98bd` (0.22.0).

A single `PREFIX/ac-agents` root makes future fresh installations easier to locate,
reproduce and inspect. The prefix is a parent directory and defaults to the destination
runtime user's real home. Tools live in `bin`, connector code in `agent-connector`,
account profiles in `model-environments`, and environment/template configuration in
`conf`. Each project's singular `project.NAME.config` lives beside its editable prompt.
Central path helpers drive runtime, authentication, lifecycle and Ansible references
so profile discovery and authentication clearing remain within the correct scope.

Systemd user units and Podman engine storage retain their standard real-home locations;
units explicitly reference the installation root. Existing parent directory ownership
is preserved. Fresh-install preflight refuses legacy layouts, unsafe ancestors and
conflicting same-user service namespaces rather than creating an overlapping environment.
Native profile credential isolation and validated archive-link/cache handling remain
unchanged. Deeper paths are checked against actual Unix socket byte limits.

The user explicitly prohibited deployment to the current environment. This change is
therefore source-only: no target deployment, credential migration or model call ran.
Controlled migration prerequisites are documented separately; an executable migration
procedure and fresh installed acceptance remain future work, not verified deliverables.

Validation: Python 3.12 executed all 191 local tests without skips; production Ansible
lint reported zero failures and warnings across 149 files. Regression tests cover
project-local configuration and lifecycle rebasing, profile-auth copy scope, actual
socket limits, destination-prefix forwarding and rendered systemd path quoting.


## Clarify project ownership and defer CLI renaming

The installation-layout implementation `40c98bd` retains the existing command
behavior. Operator documentation now calls its named unit `PROJECT`: one project
owns one team, and roles identify participants within it. Current command parameters
are documented to make this distinction explicit. A proposed shorter verb scheme
is tracked in TODO only; no command/subcommand renaming is implemented here.
The live broker-hook SELinux connection blocker remains separately under diagnosis,
without a claim that the source-only layout or these documentation changes fix it.


## Generate scoped permissions and communicate blocked approvals

Proposal documentation: `70c686d` (0.22.4).

The next permission-management design separates workspace trust and onboarding
from tool approval. Generate operator-controlled allow/ask/deny policies per
project and role before launch, permit only authorized broker operations within
project scope, and preserve private/corporate and hidden-observer boundaries.
A deterministic private notification relay should correlate sanitized approval
metadata in SQLite without requiring a blocked model turn. Process launch must
be distinguished from readiness and waiting for approval. The initial operator
path remains attaching the exact tmux role; no blind Enter or timeout may approve
an action. Supported native hooks/protocols and unimplemented transport gaps
are documented; a unified approval CLI is not claimed.

This is source-only documentation. No policy generator, relay, model call, trust
acceptance or deployment ran. The user subsequently put implementation on hold
while completing interactive native introductions. Documentation diff checks
passed; new runtime behavior was neither implemented nor tested.
## Private passive summarizer and observer — source only

Implementation: `e6b2a60` (0.29.0), isolated feature branch; no deployment.

The user changed the role design: only orchestrator, builder, investigator and
challenger participate in team activity. Summarizer and observer read raw
communication privately, never answer participants or ask the orchestrator for
management, and never send feedback into the team. This supersedes the earlier
observer-to-orchestrator stop recommendation and orchestrator-requested summary
workflow. Private/corporate connectors retain their separate existing scope.

Remove reader registration, worker messaging targets, shared artifact mounts and
mentions in generated participant rosters. A deterministic host listener uses the
existing broker stream and message-only SQLite recovery, with short event burst
coalescing and queued batches while readers are busy. No timed model polling.
Readers receive private read-only raw context and write individual private drafts;
private lifecycle callbacks cannot perform broker operations. The host appends
changed drafts to separate operator-only SUMMARY/ASSESSMENT outputs. Preserve
existing private mount labels on newly written raw inputs. Initial reader support
uses Claude profiles, with unsupported assignments rejected explicitly rather
than silently changing provider. Native approval/onboarding controls remain.

The earlier DECISIONS.log native append verification failed: ownership/mode were
correct but the Ansible-created file had user_home_t rather than its shared
workspace's container_file_t label. The narrow label correction was preserved
as local WIP and not deployed after the user's stop/change instruction. The log
remains empty; new project creation no longer enables this superseded workflow.

Isolation does not erase old conversation knowledge or conceal framework source
from a worker explicitly tasked to inspect it. Operator-owned instructions and
history require a separately reviewed stopped migration. Source tests cannot
prove native event hooks, entitlement, permission handling or restart behavior
on a live deployment. Deployment remains explicitly held. Validation: 249 unit
tests passed, including raw-feed privacy, worker registration, role/mount
isolation, callback boundaries, busy-event coalescing and report deduplication;
production Ansible lint passed. Shared installation-prefix checkout unchanged.

Also document the latest collaboration rule: prefer automatic subagent completion
notifications instead of fixed-interval polling; status checks need a blocker,
missing notification or task-specific reason. External jobs still need verified
outcomes. This aligns with the separately documented source-layout session rule.

## Fresh integrated installation and private readers

Implementation `6d18113` combines the approved prefix layout with the latest runtime fixes. Implementation `515e2b5` integrates private event-driven readers, the operator-only SUMMARY.md, and the dedicated Codex sandbox role in complete and portable deployment. This provides one current fresh-install configuration while preserving existing environments until their separate migration is approved. The authentication vault, model selection and general permission automation remain on hold. Unit checks cover the merged runtime paths and private-reader boundaries; deployed native acceptance remains a separate verification.

Implementation `c21218d` aligns native provider verification and disposable deployment checks with the prefix layout and private-reader isolation. This avoids deploying a passing unit-tested source tree with an obsolete shared-observer acceptance check. The existing development VM is not changed by these integrated fresh-install commits.

## Exact disposable-clone retirement and fresh replacement

The encrypted retirement definition now binds its selected name to an explicit
authorized name; other clones, the original environment and source image remain
protected. A fresh replacement clears the previous recovery address so provisioning
discovers only the new guest. Implementation: `4bc66f5`. Four focused retirement
safety tests passed.
## Selective bootstrap authentication replication

Implementation: `bf22a56`.

The operator authorized replicating enabled bootstrap model authentication from an
existing environment to a fresh deployment, followed by separately bounded model
checks. A dedicated Ansible role/playbook uses protected delegated capture and
module stdin, with no persistent credential bundle. It copies supported native
credential documents and only the explicitly allowlisted provider/onboarding
material required for each context. Existing target credentials remain untouched;
project-role refresh streams, workspaces, sessions, SSH and broker secrets are
excluded. Work and private profiles remain independent.

No-follow directory traversal, private permissions, active bootstrap writer
guards, complete manifest preflight and atomic missing-only publication protect
source and destination state. Each profile rolls back only its own new files on
publication failure. The target's secret-free metadata report lists restored,
skipped and missing profiles and accepted vault material paths/field names. A
later external vault stage remains separate and has not been implemented. No
legal consent, paid fallback, native restart or model inference occurs in this
transfer playbook.

Validation passed: the full 263-test suite, an additional focused writer-scope
regression (14 transfer tests total), and production Ansible lint with zero
findings across 176 files. These were synthetic/local checks, not proof of live
provider entitlement. Actual transfer and bounded access checks remain pending
the successful fresh AAP deployment and are not claimed as completed.

## Preserve native JSON across Ansible transport

Fix: `01ced81`.

A disposable local Ansible acceptance test found that native templating could
convert captured JSON text into a mapping before passing command stdin. Explicit
JSON deserialization/serialization keeps the restore helper's supported transport
format and avoids relying on implicit conversion. Errors report only fixed helper
diagnostic codes; neither native payloads nor raw exception details are exposed.

Actual model-free Ansible role execution passed metadata-only preflight (six
profiles present), missing-only restore (six restored) and an idempotent rerun
(six existing profiles skipped), with temporary helper directories removed. All
15 focused transfer tests and production lint for the role/playbook passed. These
checks used synthetic credentials and did not copy or read real authentication.
## Preserve source-review findings for later assessment

Implementation `613b5cf` adds thirteen review-only backlog items from the team review of snapshot `6b314eb` (0.28.1). The purpose is to preserve evidence and open questions without approving fixes or carrying rejected claims into the active defect list. Current-source reassessment and live verification are required because the installation and private-reader design have changed since that snapshot. Only generic findings were retained; raw conversation and environment information were excluded. Validation: documentation diff check passed; no runtime or system change was made.

## Consolidate parallel development for version 1.0.0

The release integrates `f8a4305` (fresh definition and guarded retirement), `1cee4f2` (selective authentication transfer, including its synthetic Ansible transport validation), and `c7c656b` (review-only backlog) with integrated source `a61ce4e`. Branch release-note collisions were combined without rewriting their original commit histories. The final release snapshot is 1.0.0; these integration/documentation commits belong to that same consolidation rather than claiming separate released versions. Subsequent fixes resume patch increments. Existing environments remain unchanged by source publication. Provider auth material is excluded from Git; encrypted deployment definitions are permitted. Live AAP, auth and team acceptance remain separate checks after publication.

Release implementation `036aaa4` reconciles the 1.0.0 source scope and incremental branch history. Documentation `d969bb8` updates the active acceptance plan. The active fresh-install/transfer/native-team acceptance plan replaces obsolete fresh-test holds, while existing environment migration, external auth vault and broad permission automation remain separately constrained.

## Match Mistral's native Vibe installation metadata

Fix: `b1bec8f`.

Mistral work/private directories retain their public profile names, while the
installed vendor harness identifies its flavour as `vibe`. The bootstrap transfer
validator now checks this actual installed metadata instead of rejecting an
otherwise supported source. The fixtures use the same native flavour. All 15
focused tests, including actual local Ansible preflight, six-profile restore and
missing-only rerun, passed again using synthetic credentials only.

Release source also includes Vibe metadata compatibility implementation `8113b41`: native Mistral installations identify their harness flavour as vibe. Synthetic protected Ansible transfer checks verify capture, missing-only restore and rerun preservation without reading live credentials.

The final 1.0.0 source validation passed 283 unit/fixture tests and offline production Ansible lint across 183 files with zero findings, using the pinned certified collection. The test suite includes synthetic protected Ansible authentication preflight/restore/rerun; no live auth data or VM was changed by these source checks. Native AAP/team acceptance follows the published source release.

## Fresh account preflight under non-native Ansible templating

Implementation `2667dce` normalizes an absent passwd record to an empty list before any home inspection, and requires a valid record before resolving installation paths. Ansible core 2.16.19 converted None to an empty string, causing the previous None test to succeed and index a missing home field. A real localhost read-only regression now includes the actual preflight tasks against a nonexistent synthetic account and verifies legacy home checks are skipped. Existing-account legacy migration guards are retained. Focused layout tests and role production lint passed; no live host or credentials were changed by the reproduction.

Full validation passed 284 tests and production Ansible lint across 183 files with zero findings before publishing the patch. Live AAP recovery remains a separate outcome check.

## Resume an existing clone without provisioning again

Implementation `db3baa6` fills only the encrypted recovery guest address in the current test definition. The clone already existed when preflight failed; a guest_config rerun registers it from the recovery context and skips image cloning/provisioning. A future fresh run must select an unused clone identity and an empty recovery address in a separate definition. Encryption roundtrip and structural comparison verified that no other environment values changed. Ten focused portable-deployment tests and the documentation diff check passed. No VM or model authentication was changed by this source update.

## Reproduce enabled account selection on fresh deployment

Implementation `224e5ad` adds an optional explicit enabled-profile list to Ansible deployment. Previously the runtime initialized absent environment.conf by enabling every installed native profile, which differed from the intended selected-account environment. A nonempty known unique list seeds the exact existing eight-profile schema with private permissions; empty/default keeps previous behavior. Existing operator edits are preserved unless reconciliation is explicitly enabled. The encrypted test definition selects six profiles independently of source auth state. Real Ansible tests verify default no-op, exact schema/mode, rerun preservation, explicit replacement and invalid-list refusal. No credentials are copied and no services are restarted by this selection task.

Full validation passed 287 tests and offline production Ansible lint across 186 files with zero findings before publication. Target application remains an explicitly authorized separate AAP operation.

## Fresh personal-provider bootstrap dependency order

Implementation `e8c3d9e` installs the canonical native launcher, login-result helper and installation-path helper before Antigravity publishes agy/gemini/login command links. The personal-provider role previously assumed generic native_auth had already left the launcher behind, but generic fresh deployment invokes the provider first. Shared-source copies make both standalone and generic bootstrap independent of that accidental ordering; no forced dangling links or authentication reads are introduced. Two real Ansible regressions use a local fake artifact on empty profiles, verify functioning version-only commands and idempotent reruns, and confirm no provider token was created. Those checks and thirty native-auth/login/provider regressions pass; full production lint passes across 187 files with zero findings. Live recovery remains a separate AAP operation.

## Capture authentication from historically renamed profiles

Implementation `d4b19f2` accepts only three known original installation directory labels on source capture: gemini-work/gemini, codex-priv/codex, and mistral-priv/mistral. Earlier context renames left this nonsecret metadata unchanged, so strict canonical source checks incorrectly rejected otherwise matching profiles. Compatibility is explicitly capture-only: fresh destinations still require canonical labels, and provider, native flavour, private filesystem permissions and context separation remain enforced. No source metadata or authentication is modified. Eighteen synthetic transfer tests pass, including preflight, three-label capture/restore, unchanged source files, wrong-context/provider/flavour refusal and strict destination rejection. The actual disposable Ansible transport regression remains passing; role/playbook production lint passes with zero findings. Live transfer remains a separately authorized AAP operation.

## Explicit recovery from a known working private Codex stream

Implementation `b70e435` introduces a separate protected Ansible recovery role for an explicitly selected archived builder cache. A bootstrap cache can remain structurally valid yet be rejected by server routing, while a later user-authenticated role session of the same identity has a separate working stream. Selection requires a named known session rather than file age. Source binding, private ownership/modes, no-follow traversal, canonical enabled destination and stopped native/container writers are checked. Account IDs, JWT subjects and issuers must match, and the candidate access must be unexpired. Validation-only is the default and checks both endpoints without replacement. Explicit execution atomically replaces only the existing matching-account .codex/auth.json; source/archive remain unchanged. Local audit stores safe named-stream provenance and unverified model access only. Six recovery regressions include actual disposable Ansible preflight/replacement/rerun and mismatch refusal; eighteen existing transfer regressions pass too. Full production lint passes across 195 files with zero findings. No live model request or credential change was made by source validation.

## Recover a refresh-capable private Claude session explicitly

Implementation `cd5b79c` adds a separate private Claude recovery role without changing the verified Codex flow. An explicitly selected archived private-connector session can retain a refresh token missing from an older bootstrap cache. Source HOME/.claude.json is bound explicitly rather than discovered by fallback; account UUID and organization UUID must both match preserved destination .claude/.claude.json metadata. Claude opaque credentials are checked structurally, not interpreted as JWTs; an expired access token is allowed only with a candidate refresh token present, leaving native refresh and usable-access confirmation to a separately authorized bounded request. The default validates both endpoints without replacement. Explicit execution replaces only the existing private credential after permission/context/writer and account checks. Source/archive and both account metadata files remain unchanged. Four Claude regressions include actual disposable protected Ansible validation/replacement/rerun and mismatch refusal; six existing Codex recovery regressions still pass. Focused role/playbook production lint passes with zero findings. No provider requests or live credentials changes occurred during source validation.

## Recover a recognized token-cleared private Claude target

Implementation `403a847` handles the exact native destination state left by a failed expired-auth request: empty access/refresh strings with the seven correctly typed native OAuth fields retained. The previous recovery parser required an existing usable credential and therefore refused the cache it was intended to repair. The exception is destination-only and rejects arbitrary empty/malformed records or API-key additions. Source refresh-bearing validation, matching preserved account/organization metadata, context, private ownership/modes, no-follow paths and writer guards remain mandatory. Helper errors expose only static allowlisted refusal codes; protected logging stays enabled. Twelve focused tests plus one additional diagnostic-redaction regression pass, including actual disposable Ansible cleared-target validation/replacement/rerun, account mismatch refusal and malformed target preservation. Role/playbook production lint passes with zero findings. Live source and target credentials were not changed by diagnosis or source validation.

## Prepare isolated native setup before the first project turn

Implementation `d4ecf6d` addresses fresh projects stopping at vendor onboarding
while their copied authentication is already present. Project creation seeds
Claude theme/onboarding and exact workspace trust, and Gemini CLI workspace trust
and container update defaults. Launch reconciles missing defaults after account
selection, preserving existing preferences, explicit distrust and authentication.
Private JSON writes refuse symlinked directories/files and malformed state.

Before the Codex TUI starts, the installed native app-server reports current hook
hashes. Only three exact generated token-bound broker commands, expected events,
source path and behavior qualify for persisted native trust; unexpected hooks
require operator review. Native configuration writes are verified by a second
hook query. No algorithm is invented for vendor hashes, no trust is copied from
another project, and no blanket hook/tool/sandbox bypass is used. Provider legal
consent and login remain separate from project setup. The original home-level
environment is not migrated.

Validation passed 315 unit/fixture tests, including native-stdio synthetic trust
roundtrip, token/source/behavior mismatch refusal, malformed/symlink state guards,
explicit distrust preservation and idempotent defaults. Offline production Ansible
lint passed across 204 files with the already installed pinned certified
collection. Native fresh-project acceptance on the target is a separate check;
these source results do not claim model access or unattended tool approval.


## Store authorized encrypted snapshots in the companion repository

The operator explicitly replaced the previous outside-all-Git rule for model
credentials. The private assistant-team-secrets companion may now hold Ansible
Vault-encrypted authentication snapshots and deployment configuration. The code
repository still excludes model credential payloads; plaintext credentials,
password files and decrypted output remain excluded from Git. This change makes
repository access the intended project boundary while retaining encryption.

Documentation implementation `20af2ae` updates active collaboration/security rules,
operator guides, authentication documentation and TODO status. Companion capture
implementation `9058235` saves the explicitly selected original bootstrap stream
and its existing deployment definition with the external vpf. Six enabled profiles
supplied nine allowlisted native inputs; two disabled profiles were excluded.
Private exact decrypt-and-compare and staged ciphertext/header checks passed.
No source write, provider call, implicit role-cache selection or automatic restore
integration occurred. Login freshness and entitlement remain unverified; the
existing reusable exporter draft still needs a reviewed output-policy update.

The source documentation also records completed native onboarding acceptance at
1.0.19: all eight fresh role terminals reached input prompts without setup gates,
installed hashes matched source and the model-free project suite passed. The
additional native restart attempt failed the separate private-Claude auth guard:
its copied role cache was token-cleared and its bootstrap access token expired.
This is not recorded as successful restart or current provider authentication.


## Explain unavailable role sessions before attaching

Implementation `7bf1d51` checks the requested role container and native tmux
session before interactive attach. Previously a project that had only been
created produced a raw Podman missing-container error. Missing/stopped projects
now explain the start command; missing roles in otherwise running projects explain
the role launch command. Starting/stopping, paused, failed and unknown states point
to status inspection; dead native panes explain relaunch. A live role remains
attachable for debugging even when another dependency is unhealthy.

Attach never starts services, launches models or changes permissions implicitly.
If the session disappears between preflight and attach, a readable status message
replaces the subprocess exception. All 96 project-related tests pass, including
seven dedicated attach scenarios covering negative states, missing/dead tmux
sessions, live diagnostic attachment and a stop race. Documentation diff checks
passed. Target application is a focused configuration update, not a VM reprovision.

## Restore the exact native conversation after project stop/start

Implementation `7e740fa` preserves each role's exact native session identity in
its private, mounted account home. Previously the files survived but restart
opened new conversations. Claude and Codex live identities come from native
process metadata; Gemini uses a native SessionStart metadata hook, with unique
main-history adoption for existing sessions; Antigravity uses its native workspace
conversation map. Startup uses explicit session IDs and refuses ambiguous or
missing confirmed histories instead of guessing the latest conversation.

Pointers contain identity metadata only, are atomically written with mode 0600,
and must match the role, provider and account profile. Subagent histories are
excluded. An empty current session after clearing a conversation cannot revive
an older history. Stop captures identities before service teardown; start checks
all role histories before launching harnesses. Saved history is preserved, but
process memory and in-flight tools are not checkpointed. Existing authentication,
MCP isolation, sandbox and native approval settings remain enforced.

Validation: the full unit suite passed 348 tests before the final five dedicated
native-process identity cases were added; all 25 native-session cases then passed.
Production Ansible lint passed on 208 files. Read-only target metadata probes
identified current Claude/Codex sessions and the existing Gemini main history,
including empty connector sessions. No running operator project was restarted or
assigned additional work for these checks. These checks do not claim a native
provider inference round trip after restart.

## Add native Mistral work and private team agents

Implementation `8cd4e57` adds Mistral Vibe as an alternative for each visible team
role, with separate work/private native homes, authentication, prompts and saved
conversation identities. Passive readers and restricted external connectors stay
on Claude to retain their existing tool boundaries. The default team assignments
and environment enablement are unchanged; a work account never falls back to a
private credential. Existing native login preparation is reused.

The stock broker protocol already accepts the real Mistral type. A small local
adapter generates native Vibe MCP/hook configuration, scopes folder trust, retains
operator configuration and tool approvals, and delivers addressed inbox updates.
The native configuration helper uses the already installed profile-local Python
runtime; no additional host Python dependency is needed. Certified Podman content
builds the pinned connector extension from the existing Vibe base image. Stopped
project type changes update broker type metadata without rotating tokens or
removing discussion history; active projects are not changed implicitly.

Native Vibe has no prompt-start hook before its first tool, so busy-state reporting
cannot cover that initial interval exactly. Its post-agent continuation is bounded
by the native retry limit. Normal tool/inbox hooks and fixed terminal nudges remain
the delivery mechanism; no new polling process, broad permissions or paid-provider
fallback is introduced. Exact conversation restoration supports both native legacy
and unified session metadata and excludes nested agents.

Validation includes the full 388-test suite before final focused identity/config
cases were added, dedicated account-isolation and broker-metadata regression
checks, and production Ansible lint. Generated MCP and hook definitions were also
accepted by the installed native Vibe schemas without provider calls. Deployment
and disposable model-free integration checks do not establish current subscription
entitlement or authenticated model access for either account.

## Identify encrypted configuration consistently by filename

The operator requested the `filename_vault.yml` pattern for encrypted configuration.
Implementation follows the same convention in both the application repository and
its private companion store. Application implementation `7797d68` renames
five tracked Vault files and updates operational playbook paths, current operator
examples and lint exclusions. The companion implementation `751ce89` renames its
three encrypted snapshots and updates its README and repository rules.

All eight files retained identical ciphertext bytes; no key, password, Vault ID,
secret content or credential boundary changed. The CaC capture remains encrypted
with its original Vault label. Historical release snapshots and decision entries
retain their original paths because they describe earlier source revisions.

Validation: all thirteen operational application references resolve to existing
files following the new naming rule; all nine affected playbooks pass syntax
checks and production Ansible lint passes. A read-only controller scan found no
current credential, job-template or inventory-source filename reference requiring
a patch for the renamed companion snapshots. No VM provision, provider request or
credential transfer was run for this naming change.

### Deployed Mistral integration acceptance

The 1.2.1 source was deployed successfully through the existing AAP configuration
job. Disposable, networkless checks passed separately for both account contexts:
the actual Vibe image/version and full native configuration schema, real Mistral
broker registration, authenticated MCP gateway/shim, addressed message delivery,
busy/idle transitions and native session-pointer recording. All test-owned
resources were removed. Existing operator containers and environment account
selection remained unchanged. No provider credentials were loaded or copied and
no model calls ran, so this does not claim current authenticated model access.

## Separate active encrypted configuration from application code

Implementation `005b403` removes five active encrypted deployment/recovery inputs
from the current application tree. Their unchanged ciphertext is committed under
`vaults/configuration` in the private companion store, implemented by `bf46465`
there. The original bootstrap/deployment snapshots and CaC capture remain separate
historical captures; they were not replaced or merged.

A shared Ansible role resolves explicit caller overrides, then AAP-injected file
paths, then the sibling private checkout. All nine existing consumer playbooks use
that loader, retaining their namespaces and operational guards. Missing inputs
fail without falling back to application files. Configuration loading remains
protected by no_log. Current code contains no Vault ciphertext blobs; old Git
history is deliberately not rewritten.

One custom AAP credential supplies five encrypted temporary files. Its separate
Vault-password credential performs normal runtime decryption. The synchronization
playbook reads ciphertext using slurp, verifies Vault headers and records source
revision/checksum metadata. It refreshes changed snapshots and optionally adds
associations while preserving existing credentials. This uses documented named
file injectors and available Ansible built-ins; no runtime GitHub token, new
collection installation or repository checkout is required inside deployment jobs.
The private repository is authoritative, and operators resynchronize AAP after
committed configuration changes.

Six affected job templates retain their existing credentials and now receive the
snapshot credential. Obsolete application-relative recovery overrides were removed
without changing their remaining variables. Existing source-control credentials,
VM guard definitions, provider boundaries and native login states were preserved.

Validation: all 401 tests and production Ansible lint passed. All five real inputs
loaded successfully in a protected localhost-only Ansible run and in AAP through
the actual injected-file credential. The repeat synchronization reported zero
changes. Ciphertext bytes were compared against their source versions. No VM
provisioning, retirement, provider request or authentication transfer was run for
the migration. The temporary validation template is removed after acceptance;
the read-only validation playbook remains available for future checks.

## Restore model authentication from the companion vault and refresh it through AAP

The operator requested that complete deployments restore model authentication
from encrypted companion Git rather than require a source VM or repeated logins.
Implementation `9e144ed` adds a separate missing-only restore role after native
installation, environment selection and Vertex configuration. Enabled destination
profiles must all have snapshot entries before any credential is written. Existing
credentials and work/private account boundaries are preserved; project sessions,
conversations, workspace data, permissions and legal consent are excluded.
Decrypted payloads use protected module stdin, private native files and temporary
facts with no_log, diff protection, cleanup and a secret-free local report.
Saved credentials are not evidence of current model entitlement or unrevoked
provider grants. No inference runs automatically during deployment.

The same implementation adds the dedicated refresh playbook and a reproducible
AAP-template setup role. After operator reauthentication, the explicitly selected
bootstrap source supplies only allowlisted credential/provider files. Missing or
invalid enabled profiles and removal of stored profiles abort publication.
Unchanged captures do not create commits. Changed captures are encrypted from
stdin and committed/pushed only to the private companion; successful publication
is followed by synchronization of AAP's ciphertext snapshots. A repeat unchanged
refresh can repair an earlier interrupted synchronization. Work/private source
bindings stay encrypted; companion changes are `e707939` and `eaac37c`.

AAP now injects six encrypted inputs. Because an in-use credential schema cannot
be edited, a separate six-file type/credential replaces the previous association
on explicitly selected templates. Other credentials and prior schema objects are
preserved. Deployments receive ciphertext plus normal Vault credentials, never
the maintenance Git key or controller token.

Fix `4ac2f71` makes source capture/cleanup explicitly use SSH and resolves the
existing-target restore runtime account from the connector environment. Fix
`d869a8a` injects a trusted controller CA bundle into the refresh execution
environment while keeping certificate checks enabled, and verifies a dedicated
non-superuser/non-auditor maintenance identity. Setup grants Admin only on the
snapshot credential; its GitHub deploy key is writable only for the companion
repository. No global roles or trust bypasses are introduced. Only unused
maintenance resources created during this implementation were removed.
Fix `3b93aba` excludes temporary inventory binding from persistent change counts.

Validation includes the full secret-free suite, production Ansible lint and
synthetic encrypted restore/refresh safeguards. Actual AAP restoration into a
disposable destination restored six enabled profiles; its repeat reported zero
changes (jobs 2065/2068). Existing-target restoration preserved all six current
credential streams (job 2088). The refresh completed source capture and encrypted
AAP synchronization with the dedicated credentials and verified TLS (job 2086).
The real capture matched stored authentication, so publication was
correctly skipped; changed-input encryption was tested synthetically. The
maintenance setup repeated with zero changes. Temporary acceptance resources
were removed. No provider requests, team restarts or VM provisioning were part
of this authentication integration test.

## Remove deployment and recovery Vault files from code history

The operator requested removal of the old encrypted environment, fresh-test,
retirement and provider-recovery configuration files from the code repository's
entire history. Both historical filename conventions were removed from all
published branches and tags. Current encrypted configuration and authentication
snapshots remain in the private companion repository; repository visibility and
credential boundaries are unchanged. This extends the external-configuration
migration implemented by `005b403`.

The history rewrite preserves every commit and parent relationship. Validation
compared all 247 rewritten commit trees with their originals and confirmed that
only the ten selected Vault paths were removed. The rewritten pre-documentation
main commit is `3459e0ecc45ba186192233aa43e770a68530d6a5`; it retains the same
current application tree. An external encrypted recovery backup was verified
before publication, and local working changes, staging and stashes were preserved.

Old clones must be replaced or independently scrubbed before pushing again.
Historical releases keep their code but require separately supplied environment
configuration. Rewriting published refs does not itself purge GitHub's cached
objects or independently retained copies.

## Publish the code repository after separating private configuration

The operator requested public visibility after the historical deployment and
recovery Vault files were removed and the current source was checked for
sensitive information. The reviewed source was `b45ec62` (version 1.4.5).
GitHub's repository visibility setting was changed to public and verified through
the API. The companion repository remains private and retains the encrypted
environment configuration and authentication snapshots.

Current deployment instructions now allow unauthenticated HTTPS access to the
public code repository. Authorization for the private companion remains separate.
Existing AAP source-control credentials and project settings were retained.
The operator declined a GitHub cache purge after reviewing the history rewrite;
publication does not imply that old cached objects were physically removed.

## Verify a complete fresh installation with automatic authentication

The operator authorized removal of only the previous disposable clone and a
complete installation of the next clone. AAP jobs 2100 and 2102 verified the exact
retirement and preserved all other domains and the golden image. Complete job
2104 passed on release 1.4.4 without retries or code repairs, including all six
enabled authentication restores, full OS updates and project-isolation checks.
The execution revision was `9049fcd384c6e826a75771cecb81f7d35e9504e6`, before
the subsequent history cleanup; the corresponding rewritten source is `3459e0e`.
Companion implementation `69c0a99` preserves the new encrypted recovery binding
while retaining the original, narrowly authorized retirement target.

This establishes fresh deployment reproducibility and private credential-file
restoration, not live model entitlement. No model calls were made. Detailed
acceptance evidence belongs in DEPLOYMENT_TEST_RESULTS.md.

## Govern VM lifecycle through inventory and launch surveys

Implementation `a8af7f2` replaces per-clone Vault edits with required deployment,
teardown and graceful-shutdown target surveys. Infrastructure and authentication
remain encrypted, but live AAP inventory is authoritative for exact VM bindings,
managed membership and inherited `prod` deletion protection. Unknown, ambiguous
or incomplete inventory responses fail closed. A dedicated nonadministrator
identity has inventory-only administration; neither the existing authentication
maintenance identity nor its permissions were reused. Arbitrary launch variables
and simultaneous runs are disabled on lifecycle templates.

Provisioning registers the discovered guest before configuration, and recovery
uses inventory addressing. Teardown retains original-installation, exclusive-disk,
survivor-domain and golden-image safeguards, rechecks production membership before
deletion, and removes only the retired inventory entry after successful checks.
Shutdown preserves domain definitions and disks. Production marking is a separate
inventory action after acceptance, never libvirt metadata.

The operator authorized keeping the original installation shut down, retiring
only the current disposable clone, deploying its successor independently of the
original, testing it and then marking that successor production in inventory.

## Release exact recovery guests after normal configuration succeeds

The operator approved automatic removal of the additional IPv4 recovery
quarantine after verified generic guest setup, with production destinations
remaining blocked. Implementation `f1836fb` derives the actual libvirt bridge and
uses authenticated guest facts before invoking a shared, exact-revision-pinned
AutoDeploy role in the same job. Existing source API, CA, Git writer and Vault
credentials save the release in existing policy captures and source inventory.
No separate job, service, credential type, model call or new secret store is
introduced. Configuration-only retry remains available for existing guests;
ordinary non-recovery deployments retain their prior behavior.

The shared role is pinned to AutoDeploy implementation `183d3ce`. Nine focused
generic guest tests, syntax checks and production lint passed; shared runtime
and native-role tests cover exact identity, publication failure rollback and
retention after durable publication. Live acceptance is verified through the
existing source-side generic VM template rather than recloning a guest.

## Pin the corrected native guest provenance verifier

Implementation `93719c7` pins shared AutoDeploy fix `d2d7254`. Generic bootstrap
saves provenance in persistent libvirt XML after startup; the verifier now
requires that saved metadata and independently checks exact running guest
ownership. A present live description must also match. This preserves the
existing bootstrap interface and release policy without restarting the VM.

The shared role also checks failed command results before parsing JSON or
considering rollback. Sixteen focused shared runtime/publication checks and
production lint passed, including an actual read-only target check. No new
credential, job, authentication fallback or permission scope is introduced.

## Verify normal-job release without reprovisioning

The existing source template's configuration-only job 3282 passed using revision
`6098490` and shared verifier implementation `d2d7254`. It verified the existing
guest, applied its exact release, published the encrypted transition and updated
source inventory in the same job. Independent checks confirmed unchanged VM
definitions and normal services, production denial before broader allowances,
working public connectivity and blocked production access. Saved API tokens,
allocation history and existing literal template tags were preserved. No
provisioning or package-update stage ran. This verifies the generic guest hook;
other guest restrictions and complete recovery acceptance remain separate.


## Keep the shared release dependency compatible with portable source AAPs

Implementation `9c7b87d` updates the existing exact-revision dependency to
AutoDeploy `a522e7b9c2e0af4bd5049682ce00dde356c5a32f` (0.37.0). Shared publication
now preserves an AAP inventory display alias through its existing verified
physical VM ownership and can run on a fresh source without an optional Hactar
inventory. Missing optional inventory is accepted only after authenticated
source API superuser visibility is proved; required inventories, exact guest
identity, trusted TLS and production destination blocks remain mandatory.

This changes the existing pin rather than adding a job, credential interface,
wrapper, service or configuration store. Source and home operator guides explain
the resulting behavior. Nine focused recovery tests, the generic deployment
syntax check and scoped production lint passed. No Assistant deployment, model
call or guest/firewall action was performed for this dependency update. The
recorded normal-job acceptance for the earlier shared revision remains separate
from verification of the new pin.


## Pin the durable native-rule correction

Implementation `002e0ff` advances the existing shared dependency to AutoDeploy
`1e8988040990c168d4ae17567cae0dc71e1480cf` (0.37.2). The shared correction saves
only the exact approved installation or management native firewalld grant with
its policy aliases, preserving previous declarations and refusing conflicting
selected-rule states. This keeps later host firewall reconciliation consistent
with approved live grants. The same upstream revision fixes absent group
variables at the collection boundary without changing explicit values.

Inventory alias handling, verified optional-Hactar absence, production protection
and the existing job/credential interfaces remain unchanged. Nine focused generic
recovery tests, deployment syntax and scoped production lint passed. No live
Assistant deployment or model/provider call ran; the earlier normal-job evidence
continues to describe its original recorded revision rather than this new pin.

## Authenticate private firewall source through existing encrypted files — 2026-11-09

Implementation: `65a11ce93b2d24867e02b57ee4b063007fc76a82` (1.11.14).

The existing environment and fresh/retire configuration files carry the approved
source-only reader. Explicit playbook/task bindings expose that one setting to
the shared native checkout on the required hypervisor and guest plays. Strict
recovery routing/VM metadata and the allocation writer credential remain intact.
The shared dependency selects AutoDeploy `b1587dc` (0.49.10), retaining the fixed
repository, exact commit, verified TLS, redirect refusal and temporary checkout.

Fourteen protected loader tests and eleven recovery tests pass; the affected
loader/recovery cases were rerun after final binding changes. Strict production
lint of the 75-file dependency closure and three normal playbook syntax checks
pass. No live import, authentication or guest deployment was run by this change;
full AAP acceptance remains separate.

## 2026-11-12 — Accept native integer metadata in protected recovery inputs

Implementation `7af610b` (1.11.18) accepts Ansible's metadata-tagged integers for
managed SSH ports and inventory repair IDs. Exact type equality rejected those
valid native loader values under Core 2.20. Explicit Boolean rejection, numeric
bounds, target identity, inventory ownership and production safeguards remain.

Four focused native-loader tests passed in the actual unmodified Core 2.20.10
EE; local current-Ansible and legacy-Core checks also passed. No EE was modified
and no Python dependency was added. Fresh AAP deployment acceptance is separate.
Version 1.11.19 records this implementation decision.

## 2026-11-14 — Prepare an explicit normal upstream-image client route

Implementation: `d4e6563cb04a9b9c0af3e0fdd8f11fdba31f633c`, version **1.12.0**, initially prepared on an isolated review branch.

The existing raw-image route is tied to isolated recovery. The requested ordinary
raw-image clients use a separate explicit normal-client input mapping. It retains
the existing encrypted bootstrap login, independently pinned hypervisor/guest
SSH and machine identity, expected network bridge, no-overwrite refusal, exact
source SHA-256 and a copied-clone hash check before customization. Empty mode
flags and unbound credential namespaces fail closed. Deployment updates are
hard-disabled and the normal clone explicitly disables cloud-init package
updates and upgrades. Existing recovery preflight, encrypted recovery binding
and release implementation files remain unchanged; normal clients never invoke
the recovery policy or release role and use distinct native provenance.

All 24 focused normal/recovery tests passed in the unchanged cached official
Core 2.20.10 EE with networking disabled. The generic playbook syntax and scoped
production lint passed. Thirteen normal-route tests also passed locally. These
checks use disposable fixtures, not a hypervisor. Version 1.12.1 documented
the initial review preparation. Version 1.12.2 clarifies the implemented normal
route under the existing client-deployment requirements; no new authentication,
service or firewall architecture is introduced. Live VM creation and package
baseline verification remain separate outcomes, not inferred from source tests.

## 2026-11-14 — Document planned Linux deployment boundaries and shared reuse

Documentation implementation: `e75f40f8a9be3d26d9b70a46a33b5092b8b347a3` (1.12.3).

The user requested two TODO points: clarify the basic and complete Linux
playbook responsibilities, and use the umbrella generic RHEL VM deployment
playbook/shared AAP base job for basic VM creation. TODO.md links the open
Beads follow-up and its shared-migration parent; both README guides and both
operator-guide templates link that same plan. Complete-deployment and inventory
registration/repair dependencies remain until a verified handoff replaces them.
This documents future work and changes no deployment behavior, existing hold,
credentials or VM state. Documentation references, exact requested checkbox
count, whitespace and unchanged deployment/repair sources were checked.

## 2026-11-15 — Show existing Linux deployment diagnostics temporarily

Implementation `12dbd7322fa6b38315f70700a704bb09db7b9821` follows the owner's
explicit `no_log: false` request until a clean deployment is verified. Twelve
YAML files in the existing basic Linux VM path change 44 logging values. Its
shared encrypted configuration loader follows the same visibility policy in
other callers. Native argument redaction, authentication, TLS, identity,
ownership, isolation and cleanup behavior remain unchanged. Raw job logs stay
private and must be redacted before sharing or committing evidence.

The existing release selector moves only to immutable AutoDeploy dependency
`a896c28c7fc66c097acf7f8a0a899fd5c2d349b1` (0.62.5), whose implementation
`afffa8ea3624551efae80310f0344294c7e9d728` backports logging to the exact
previously accepted source. No later runtime features or alternative creator
are adopted. Structural comparisons prove all other runtime values and scalar
types identical; native argument specifications and Python code are unchanged.

Seven focused identity, SSH, immutable-pin and native-policy refusal tests and
the basic playbook syntax check passed on actual cached Core 2.20.10. The
final dependency-selector guard passed again after the new pin was selected.
The dependency's 20 unchanged release/retirement tests passed; its existing
hidden-output fixture was updated to the requested visible error policy and
passed alongside the separate native CLI sanitization test. Offline containers
used no network, host mounts or writable root filesystem. No live AAP setting,
VM, guest or deployment job was changed by this code publication.
