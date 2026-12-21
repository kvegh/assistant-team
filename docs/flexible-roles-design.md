# Flexible roles and worker count — design (agreed direction, not implemented)

Status: design for review, 2026-12-21 CET. No code is changed yet. Target
version: application feature, **2.3.0**.

## Goal

A team (project) defines its own roles and its own number of workers,
instead of the eight fixed roles. Example: `security`, `architect`, `coder`,
`security2`, `architect2`, plus a summarizer and an observer.

## Agreed with the user (2026-12-21 CET)

1. A **role** is: a name, a profile (model and account), a prompt, and
   visible or hidden.
2. **One lead per team.** The lead is the operator's entry point (receives the
   goal, splits and assigns work, keeps the discussion bounded). It is a flag
   on any visible role, not a fixed name.
3. **Up to 12 workers** per team (containers). The VM has 4 vCPUs and
   12.5 GiB RAM; each container is limited to 768 MiB and 1 CPU.
4. **Changes only while the team is stopped** (add, remove, rename a role or
   change its profile). This is the current rule for profile changes.
5. **The same profile can serve several workers.** This needs one shared login
   per profile on the VM (see "Logins").
6. **The connector roles become normal, optional roles.** Today they have no
   tools or credentials and only report that limitation.

## Project configuration (proposal)

`projects/<name>/project.<name>.config` (JSON, version 2):

```json
{
  "version": 2,
  "project": "devteam1",
  "roles": [
    {"name": "architect", "profile": "codex-work",  "visible": true, "lead": true},
    {"name": "coder",     "profile": "claude-work", "visible": true},
    {"name": "security",  "profile": "claude-work", "visible": true},
    {"name": "summarizer","profile": "claude-work", "visible": false, "report": "summary"},
    {"name": "observer",  "profile": "claude-work", "visible": false, "report": "assessment"}
  ]
}
```

- `name`: lowercase DNS label (it becomes part of the container name
  `acp-<project>-<role>`); unique in the project.
- `profile`: one of the eight installed profiles (`claude|codex|gemini|mistral`
  × `work|priv`), enabled in `conf/environment.conf`.
- `visible`: visible roles talk through the broker. Hidden roles do not take
  part in the discussion.
- `lead`: exactly one visible role.
- `report` (hidden roles only, optional): `summary` (writes `SUMMARY.md`) or
  `assessment` (writes `ASSESSMENT.log`). This keeps the current summarizer
  and observer behavior; these roles still require a Claude profile.
- The prompt of each role is its `# Role: <name>` section in
  `assistant-prompt.md`, as today. `team create-project` writes a section for
  each role from the configuration.
- Limits: 1–12 roles; exactly one lead; at most one role per `report` kind.

**Migration:** a version 1 file (the eight fixed roles as a map) is read as the
equivalent version 2 list (orchestrator = lead). Existing projects keep working.

## Code changes (overview)

The fixed lists `ROLES`, `VISIBLE`, `READERS`, `ALL` and `DEFAULTS` become the
project's role list. Affected files in `app/routing/`:

| File | Change |
|---|---|
| `environment-config.py` | read and validate version 2; convert version 1; drop per-role vendor rules (`DEFAULTS`) except the Claude rule for `report` roles |
| `project-team.py` | iterate over the project's roles (start, stop, status, configure) |
| `connector-team.py` | role lists from the project; lead instead of `orchestrator`; roster text generated from the roles; colors from a palette instead of per-name; Codex hook setup by profile vendor instead of the name `builder` |
| `passive-readers.py` | reader roles from `report` instead of fixed names |
| `project-identity.py`, `project-rename.py`, `unarchive-project.py` | iterate over the project's roles |
| `validate_projects.py` | test a custom roster (for example 3 visible roles + 2 readers) and version 1 migration |

The Ansible role keeps installing the eight login profiles. The deployment
roster (`assistant_team_roles`) becomes only the default for new projects.

## Logins (necessary change)

Today each worker gets its own **copy** of the profile's login file at start
(`seed_auth` in `connector-team.py`).

- Vertex logins (claude-work, gemini-work): copies are fine (Google refresh
  tokens do not rotate per use).
- Account logins (Codex, Claude account, Gemini account, Mistral): Codex rotates
  refresh tokens, so two copies in use invalidate each other (OpenAI: "Do not
  share the same file across concurrent jobs or multiple machines"). This can
  already happen today when two teams use the same Codex profile.

Proposal: workers with an account profile use the **one** login directory of
that profile on the VM (bind mount of the directory, not of a single file,
because the CLIs replace the file atomically). To verify per tool before
implementation: concurrent use of one login directory by several processes
(Codex, Claude, Gemini, Mistral Vibe).

## Open points

- How the operator edits roles: by hand in the JSON file, or a `team role`
  command (add, remove, set profile). Proposal: JSON file first, command later
  if needed.
- Default roster for `team create-project` (the deployment roster, or a small
  default like lead + builder + reviewer).

## Verification plan

- Extended `validate_projects.py` (dummy harnesses, no model calls).
- Deployment with the functional test on v49; create and start a custom team.
- One real team run by the user (model access is otherwise unverified).
