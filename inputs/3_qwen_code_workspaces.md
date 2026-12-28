# Test 7 — Qwen Code v0.33.1 Multi-Workspace Investigation

## Context Metadata
- **Agent Tool:** Qwen Code v0.33.1 (released December 28, 2026)
- **Windows Note:** Single-file binaries listed in the v0.33.1 release notes target macOS and Linux only. Use the standard Windows Node/CLI installation for this run.
- **Separation Rule:** Qwen Code handles the multi-workspace workflow. HorizonKV replays an equivalent session context workload separately to compare cache memory and resume latency.

## Workspace Layout
1. `workspace-api/` — FastAPI gateway service sharing request validation schemas
2. `workspace-worker/` — Background job runner consuming queued payload events
3. `workspace-cli/` — Developer CLI invoking gateway endpoints with session tokens

## Release Capabilities Exercised
- Managed agents sharing a physical worker pool across isolated workspaces
- Read-only Git view verifying unchanged working tree before and after inspection
- Hosted Plan mode producing an implementation roadmap without editing files
- Encrypted session backup and cold resume check

## Investigation Prompt
Inspect these workspaces, trace the shared issue, and prepare a plan without changing files. Preserve the session so I can resume it and verify the Git state.
