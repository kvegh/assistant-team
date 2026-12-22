# Deferred work

- [x] Rebuild the harness images on UBI (resumed and implemented in source
      2.11.0 on UBI 9, user decision 2026-12-22; all four images, including
      Vibe). Not built or deployed yet.
- [ ] Future option: move the images to digest-pinned UBI 10 after actual
      guest/CPU/runtime/workload checks. Preserve pinned CLIs, rootless
      isolation and credential/MCP boundaries; verify functionality.
- [ ] MCP part 2: an `ask` tool to an information role (deferred, user
      2026-12-22). Open design: which role answers (fixed or marked in the
      project config), waiting for the reply (broker ask/wait_for_reply), and
      the gateway rule (roles cannot send to `ccng` today). Beads `ccng-wd-8wyo`.
