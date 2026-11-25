# Codex 0.164.0 Ubuntu 24 staging

This is the Redtail/Ubuntu 24 Codex variant. It uses `nono` rather than
`bwrap`, which does not work there because of its user-namespace limitation.

Deploy the wrapper, `etc/nono.json`, and modulefile to their matching live
locations. Install the Ubuntu 24-compatible Codex 0.164.0 executable as:

```
/uufs/chpc.utah.edu/sys/installdir/r8/codex/0.164.0_u24/bin/codex-real
```

The profile blocks transfer, privilege, and destructive commands. Git and find
have no added command restrictions. No guard or mount-target helper files are
needed. The 0.153.4_u24 profile uses the same rules.

The vendor executable is intentionally excluded from this repository. Before
publishing, verify with `module load codex/0.164.0_u24` and
`codex --strict-config --version` on an Ubuntu 24/Redtail host.
