# Deferred work

## UBI 10 rebuild of the Node-based CLI images

- [ ] On explicit future resumption, evaluate the owner's selected UBI 10
      target for the Node-based CLI images. Compare `ubi10/nodejs-22-minimal`
      with `ubi10/nodejs-22`, select the suitable candidate and pin its reviewed
      digest. UBI 9 is a fallback only for a demonstrated compatibility problem.
- [ ] Recheck the actual target guest's architecture, x86-64-v3 support and
      unprivileged runtime/kernel compatibility, then verify the native CLI
      versions/help and representative bounded functionality. Earlier CPU checks
      passed on the then-current hosts and Assistant VM; they do not prove a
      future guest or UBI workload is compatible.
- [ ] Preserve pinned CLI versions, rootless isolation, account/credential
      separation and private MCP behavior. Review the current 2.x deployment
      source rather than reviving removed 1.x deployment stacks. Python/Vibe
      base selection remains a separate decision. Update reproducible deployment
      inputs, documentation, relevant CaC and verified publication together.

This work remains explicitly deferred and is not a present deployment
prerequisite. Keep the currently selected Debian bases and package-download
behavior. This item authorizes no image pull, build, base replacement, live
deployment, credential or access change. The earlier documentation is preserved
in commits `a19f81d` and `f046fb53ebee8efaa8cb726b172c0a05b56315cd`; the 2.x
rewrite removed that TODO file without implementing this deferred image change.
