# Team configuration reference

Every project (team) has one configuration file:

    ~/ac-agents/projects/<project>/project.<project>.config

Format: **YAML** (since 2.10.0). Older JSON files are still read, because JSON
is valid YAML. `team create-project <project>` writes a new file with the
default team. Change the file only while the project is stopped; `team start`
refuses while a changed or removed role still runs.

## Example

```yaml
version: 2
project: demo
roles:
  architect:
    agent_profile: claude-work
    teamleader: true
  coder: codex-work
  reviewer: gemini-work
  scribe:
    agent_profile: claude-work
    visible: false
  summarizer: claude-work
  observer: claude-work
```

`architect` leads, `coder` and `reviewer` are visible workers, `scribe` is a
hidden worker, `summarizer` and `observer` write operator-only reports.

## Top-level keys

All three keys are required; no other keys are allowed.

| Key | Type | Meaning |
|---|---|---|
| `version` | integer | `2`. (`1` is the former fixed eight-role format, see below.) |
| `project` | string | must equal the project name (the directory name) |
| `roles` | mapping | role name → role value, in order; 1 to 12 roles |

## Role names

- 1–19 characters: lowercase letters, digits and inner hyphens
  (`[a-z0-9]`, hyphens not at the start or end).
- Unique, also when hyphens are ignored (`code-review` and `codereview`
  clash), because prompt headers like `[Role: Code Review]` match without
  hyphens.
- `summarizer` and `observer` are reserved report roles (see below).
- Each role needs its `[Role: Name]` section in `assistant-prompt.md`.

## Role values

A role value is either the **short form** — a profile name:

```yaml
  builder: codex-work
```

or a **mapping**:

| Key | Type | Default | Meaning |
|---|---|---|---|
| `agent_profile` | string | required | login profile the role runs with |
| `teamleader` | boolean | `false` | marks the one team leader |
| `visible` | boolean | `true` (`false` for report roles) | `false`: hidden worker, not in the discussion |

The short form is the same as a mapping with only `agent_profile`. The key
`profile` of configs before 2.10.0 is still read instead of `agent_profile`
(not both in one role).

**Profiles**: `claude-work`, `claude-priv`, `codex-work`, `codex-priv`,
`gemini-work`, `gemini-priv`, `mistral-work`, `mistral-priv`. The profile must
be enabled in `conf/environment.conf` (`team setup`). Two roles that use the
same rotating account login (Codex) can invalidate each other's copy. The
deployment fills only codex-work for Codex (from the AutoDeploy Codex login
pool); codex-priv stays installed but is not used (user decision 2026-12-23).

## Team leader

- A role leads only when it is marked `teamleader: true` (user decision
  2026-12-22). At most one role may be marked, and it must be a visible worker.
- The team leader receives the operator's goal, routes and bounds the work;
  the other roles agree file and task ownership through it.
- **Without a mark the team has no leader.** The role instructions then say
  that the operator addresses roles directly (`team attach`, or the MCP tool
  `send_message`) and that the roles agree on work among themselves.
- `team status` and `team create-project` show the team leader, if any.

## Visible, hidden and report roles

| Kind | How | Discussion | Shared workspace |
|---|---|---|---|
| visible worker | default | yes (broker, own token) | read/write `/workspace/shared` |
| hidden worker | `visible: false` | no | read/write `/workspace/shared` |
| report role | name `summarizer` or `observer`, Claude profile | no; reads the discussion privately | no; writes operator-only reports to `operator-reports/` |

Report roles are hidden by definition; `visible: true` on them is an error.

## Default team

`team create-project` writes:

```yaml
version: 2
project: <project>
roles:
  teamleader:
    agent_profile: claude-work
    teamleader: true
  builder: codex-work
  reviewer: gemini-work
  summarizer: claude-work
  observer: claude-work
```

A disabled default profile is replaced by an enabled profile of the same
vendor, if there is one.

## Version 1 files

Configs with `version: 1` (the former eight fixed roles `orchestrator`,
`builder`, `investigator`, `challenger`, `summarizer`, `observer`,
`private-connector`, `corporate-connector`) keep working. They have no team
leader; the two connector roles are skipped. Use version 2 for your own roles.

## Errors

Every error names the file. Examples:

- invalid YAML, or a duplicate key (`invalid YAML: duplicate key ...`);
- missing or extra top-level keys, wrong `project`, `version` not 1 or 2;
- an invalid or clashing role name, more than 12 roles;
- an unknown profile, a role mapping without `agent_profile`, both
  `agent_profile` and `profile`, `visible`/`teamleader` not true or false;
- two team leaders, a hidden or report role as team leader;
- a report role that is visible or not on a Claude profile.

Implementation: `app/routing/environment-config.py` (`read_config`,
`validate_config`, `role_entry`). Decisions: [design_decisions_history.md](../design_decisions_history.md)
(2.3.0 flexible roles, 2.10.0 YAML and team leader).
