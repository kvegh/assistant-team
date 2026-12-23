# Flexible roles and worker count — design

> **Superseded in part (2.10.0, user decision 2026-12-22):** the config is
> YAML, the role key is `agent_profile`, and a role leads only when it is
> marked `teamleader: true` (no implicit "first role = lead"). The current
> format is documented in [team-config.md](team-config.md); the JSON examples
> and the first-role rule below are historical.

Status: **implemented in source 2.3.0** (2026-12-21 CET). Not yet deployed or
run on the VM; the extended `validate_projects.py` has not run yet. The
"Logins" section is an analysis and a proposal only: no login change is
implemented.

## Goal

A team (project) defines its own roles and its own number of workers,
instead of the eight fixed roles. Example: `security`, `architect`, `coder`,
`security2`, `architect2`, plus a summarizer and an observer.

## Agreed with the user (2026-12-21 CET)

1. A **role** is: a name, a profile (model and account), a prompt, and
   visible or hidden.
2. **One lead per team.** The lead is the operator's entry point (receives the
   goal, splits and assigns work, keeps the discussion bounded). It replaces
   the fixed `orchestrator`.
3. **Up to 12 workers** per team (containers). The VM has 4 vCPUs and
   12.5 GiB RAM; a Codex container is limited to 3 GiB, the others to
   1200 MiB (768 MiB for all before 2.4.0), each 1 CPU. The limits are
   ceilings, not reservations: they can exceed the RAM (for example 3 Codex
   + 5 others = 15 GiB), so many busy Codex roles at once can still exhaust it.
4. **Changes only while the team is stopped** (add, remove, rename a role or
   change its profile).
5. **The same profile can serve several workers.** For rotating account
   logins this needs a shared login per profile (see "Logins"; not
   implemented).
6. **The connector roles become normal, optional roles.**
7. The format below (ordered map, first role = lead) supersedes the earlier
   list proposal with `lead` and `report` flags.

## Project configuration (implemented)

`projects/<name>/project.<name>.config` (JSON, version 2):

```json
{"version": 2, "project": "devteam1",
 "roles": {"architect": "codex-work", "coder": "claude-work", "security": "claude-work",
           "summarizer": "claude-work", "observer": "claude-work"}}
```

- `roles` is an ordered map: role name → profile. **The first role is the
  lead** (`team attach <project> <lead>`). It must be a visible worker.
- `summarizer` and `observer` are reserved **hidden report roles** (summary in
  `SUMMARY.md`, assessment in `ASSESSMENT.log`, through `passive-readers.py`).
  Both are optional and require a Claude profile.
- All other roles are **visible workers** (they talk through the broker). An
  object value is for special cases: `{"profile": "claude-work", "visible":
  false}` is a **hidden worker**: it has the shared project workspace but no
  broker registration, no connector MCP server and is not in the roster.
  Only `profile` and `visible` are accepted.
- Profiles: the eight installed ones (`claude|codex|gemini|mistral` ×
  `work|priv`); `team start` requires them to be enabled in
  `conf/environment.conf`. There are no other per-role vendor rules.
- 1–12 roles; names are unique lowercase DNS labels of at most 19 characters
  (letters, digits, inner hyphens). The 19-character limit keeps the
  role socket path `projects/<project>/profiles/<role>/ipc/agent.sock`
  within the length that `project-names.py` already checks for project names.
  Names that differ only by hyphens (`code-review`, `codereview`) are refused,
  because prompt headers ignore hyphens.
- Every error names the file, for example
  `…/project.demo.config: invalid JSON: Expecting property name enclosed in double quotes: line 3 column 1`.
  Duplicate keys are refused.
- Prompts: each role's prompt is its `[Role: Name]` (or legacy `# Role: name`)
  section in `assistant-prompt.md`. The file must have exactly one section per
  configured role; the error lists the sections to add or remove.
- **Default team** of `team create-project`: `lead=claude-work`,
  `builder=codex-work`, `reviewer=gemini-work`, `summarizer=claude-work`,
  `observer=claude-work`. A disabled default falls back to the same vendor's
  other enabled profile; without one, the default stays and `team start`
  names the disabled profile.
- **Version 1** files (the eight fixed roles as a map) keep working without
  being rewritten: they are read as version 2 with `orchestrator` as lead,
  `summarizer`/`observer` as report roles; `private-connector`/
  `corporate-connector` are skipped (placeholders without tools; starting them
  as normal workers would add capabilities) and their prompt sections are
  ignored.

## Behavior changes

- The roster text of visible roles is generated from the actual visible roles
  and marks the lead; the collaboration rules are unchanged.
- Watch colors come from a palette by role order (version 1 order keeps the
  former colors).
- Connector roles are no longer special: the `claude --tools ''` start by name
  is removed. Existing version 1 projects therefore start their two connector
  roles as normal hidden Claude workers with tools (native approvals still
  apply).
- Codex hook trust (`prepare_codex_hooks`) and Mistral broker readiness apply
  to every visible role of that vendor; hidden workers have no connector hooks.
  The unused builder-only Codex repair functions were removed.
- `team create-project` writes each role's `profile.json` from the project
  config. The deployment no longer renders a roster (`assistant_team_roles`)
  and removes the former `agent-connector/profiles/` directory.
- Start applies the config while the project is stopped: new roles get their
  profile directory, broker registrations follow the visible roles, and a
  start is refused while a changed or removed role still has a running
  container. Stop, status, destroy, archive and rename also reach containers
  of roles that were removed from the config (their profile directory and
  files are kept).

## Logins (analysis and proposal — not implemented)

### Current behavior

`seed_auth` in `connector-team.py` copies the profile's login file from
`model-environments/<profile>/` into the role home once, when the role home
has no such file yet. The role home is
`projects/<project>/profiles/<role>/accounts/<profile>/home` and is mounted
into the role container at `/home/agent` with a private SELinux label (`:Z`).
After the first copy every role refreshes its own copy.

| Profile | File (in the role home) | Kind |
|---|---|---|
| claude-work, gemini-work | `.config/gcloud/application_default_credentials.json`, `.vertex.json` | Google ADC refresh token (Vertex); not rotated on use — copies are fine |
| claude-priv | `.claude/.credentials.json` (+ `oauthAccount` from `.claude.json`) | Claude account OAuth; refresh behavior to verify |
| codex-work, codex-priv | `.codex/auth.json` | ChatGPT login; the refresh token rotates — copies in concurrent use invalidate each other |
| gemini-priv | `.gemini/antigravity-cli/antigravity-oauth-token` | Antigravity Google OAuth; to verify |
| mistral-work, mistral-priv | `.vibe/.env` | `MISTRAL_API_KEY`, a static API key — copies are fine |

The same problem already exists when two projects use the same Codex profile.

### Option (proposal): one shared login directory per profile

Mount a per-profile login directory from the host
(for example `model-environments/<profile>/.shared-login/`) into every role
container that uses this profile, and let the CLI read and write its login
file there. Constraints found in the code:

- **No single-file bind mounts.** The CLIs replace their login file
  atomically (write a temporary file, then rename). A rename onto a
  bind-mounted file fails (`EBUSY`), so the directory must be mounted.
- **The credential file shares its directory with per-role state.**
  `~/.codex/` also holds `config.toml`, which `initialize()` writes with the
  role's own broker token and `prepare_codex_hooks` writes with the trusted
  hook hashes, plus the role's sessions (used by `native-sessions.py`).
  `~/.claude/` holds settings and sessions. Mounting the whole directory
  would mix roles. A symlink from `~/.codex/auth.json` into the shared mount
  works only if the CLI writes through the symlink; an atomic rename usually
  replaces the symlink with a regular file. To verify per CLI.
- **SELinux labels.** Role homes use `:Z` (a private label per container).
  A directory shared by several containers needs `:z` (shared label), which
  every container that mounts it can read. Codex containers run as
  `ac_agents_codex.process` (`app/selinux/ac_agents_codex.cil`); the module
  may need access to the shared label.
- **Concurrent refresh.** Two processes that refresh at the same moment can
  still race (both use the old refresh token). To verify per CLI whether it
  locks or re-reads the file before a refresh.

### Simpler alternative (proposal)

Refuse, at start, a second concurrently running role (in any project) that
uses the same rotating account profile (codex-work, codex-priv; claude-priv
and gemini-priv after verification), and recommend Vertex (claude-work,
gemini-work) or API-key (Mistral) profiles for several workers. This is
small and safe but does not meet agreement 5 for Codex.

Next step: decide together which option to verify first; then test one CLI
(Codex) with two containers on the VM.

## Open points

- A `team role` command (add, remove, set profile) instead of editing the
  JSON by hand: later, if needed.
- The template on an existing VM is seeded once (`force: false`); it keeps
  the former eight starter sections. New projects get a placeholder section
  for `lead` and `reviewer` until the operator adds `[Role: Lead]` and
  `[Role: Reviewer]` starters to `conf/templates/assistant.prompt.md.template`
  (or removes the file so that the next deployment seeds the new one).

## Verification plan

- Done locally: Python compile of all changed files; pure-Python checks of
  the config validation (valid custom roster, hidden worker, version 1, error
  cases), prompt template and rendering, roster text, colors, identity rebase;
  Ansible syntax check.
- Pending: deployment with the functional test on v49
  (`validate_projects.py`: default team, custom roster with hidden worker,
  version 1 config, config error message); one real team run by the user
  (model access is otherwise unverified).
