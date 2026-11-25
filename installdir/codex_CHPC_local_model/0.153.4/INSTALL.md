# codex_CHPC_local_model 0.153.4 staging

Install this directory as the `0.153.4` local-model payload and install the
modulefile as `codex_CHPC_local_model/0.153.4.lua` in the CHPC-r8 Core module
tree.

The directory intentionally contains the site-specific wrapper, not the 258 MB
Codex executable. Place the existing verified standard Codex binary at:

```text
/uufs/chpc.utah.edu/sys/installdir/r8/codex_CHPC_local_model/0.153.4/bin/codex-real
```

The source binary is the deployed 0.153.4 payload at:

```text
/uufs/chpc.utah.edu/sys/installdir/r8/codex/0.153.4/bin/codex-real
```

Copy the bwrap 0.12 binary from the codex/0.164.0 install into `wrapper/`
(the module puts `wrapper/` on PATH). Codex's own command sandbox needs a
bwrap newer than the system `/usr/bin/bwrap` (0.4.0); without it the sandbox
fails to start, every command fails, and Codex asks for approval each time.
The outer command mask uses the same copy and is now mandatory;
`CHPC_CODEX_MASK_NETWORK` no longer disables it. The mask blocks the same
whole commands as the standard Codex 0.164.0 wrapper. Git and find have no
added command restrictions. No guard or mount-target helper files are needed.
Install `codex_model_catalog.json` as:

```text
/uufs/chpc.utah.edu/sys/etc/agents/codex_CHPC_local_model/0.153.4/codex_model_catalog.json
```

This versioned catalog changes `apply_patch_tool_type` from `function` to
`freeform`, which Codex 0.153.4 requires. The shared CHPC linker remains at its
existing `/uufs/chpc.utah.edu/sys/etc/agents/...` path.

Smoke test after installation:

```bash
module load codex_CHPC_local_model/0.153.4
codex --strict-config --version
codex debug models >/dev/null
```

These commands parse the wrapper's configuration and catalog without starting a
chat or contacting the inference service.
