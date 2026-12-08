# Project working rules

- Public repository: Ansible code with generic defaults and the application
  (`app/`). All configuration and secrets live in the private repository
  `assistant-team-secrets` (plain `aap-infra/` and `aap-content/`, inline
  vault values in `env_variables.yml`, vault ID cac). Never commit
  plaintext credentials, decrypted output or vault password files.
- The application code in `app/` is the product; Ansible deploys it
  unchanged. Changes to it are separate decisions.
- Deployment runs through the AutoDeploy use case deployer
  (`playbooks/aap-infra.yml`); AAP objects are owned by the private CaC, never
  created from playbooks.
- Ansible: certified content first (redhat.rhel_system_roles), then community
  (community.libvirt, community.general), then command/shell with the gap
  stated in a comment; idempotent; no helper scripts; `no_log` only on tasks
  that carry secrets.
- Keep README.md and README.TLDR.md current; record lasting decisions in
  design_decisions_history.md (newest first, Europe/Vienna time, who decided,
  agent choices labelled).
- Versions: MINOR for features, PATCH for fixes and documentation; a MAJOR
  bump is a user decision.
