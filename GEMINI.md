# Google Antigravity (`AGY`) & Gemini Carbon Guide

Complements `AGENTS.md` with Antigravity-specific runtime, model, subagent, and sandbox rules. Keep shared project laws in `AGENTS.md` so always-on context is never duplicated across both files.

## Gemini Carbon & Model Discipline

- **Direct execution first:** When running on `Gemini Carbon` (or `Gemini Neon`), author `INDEX.yaml`, `WRITER_PACKET.md`, single-story pilots, surgical single-file repairs, and `L4` literary reviews **directly in the main agent**. Skipping subagent dispatch for single-artifact work eliminates context-reload overhead and prevents `INDEX` drift.
- **No model downgrades on creative prose:** For multi-story waves, invoke persistent `self` subagents with `Model: "inherit"` so writers run on `Gemini Carbon` (or the user-selected frontier model). Never pass `flash` or `flash_lite` for story architecture, prose drafting, or literary critique, and never call external Ollama/Kimi scripts for the agent-authored path (`data/agent_stories/`).
- **Subagent reuse via `send_message`:** When fanning out across waves after pilot approval:
  1. Act as `L4` in the main agent and spawn at most **3 persistent `self` writer subagents** (`writer-lane-a`, `writer-lane-b`, `writer-lane-c`) with bounded file paths (`INDEX.yaml` line range + `WRITER_PACKET.md`).
  2. Save each writer's `conversationId` in `PROGRESS.yaml` under `efficiency.roster` and assign subsequent waves and surgical `L2` repairs to the **same** `conversationId` via `send_message`.
  3. Never call `manage_subagents` (`kill` / `kill_all`) between waves; idle subagents cost zero tokens and preserve loaded craft rules.
- **Browser verification:** Delegate live UI checks on `http://localhost:3000` to the `browser` subagent (`Model: "flash"` by default) rather than scraping rendered pages via `curl`.

## Antigravity Tooling, Workspace & Sandbox Best Practices

- **Python workspace interpreter:** Root `.venv` is the active `uv` workspace environment covering `backend/` (`.venv/bin/python`, `.venv/bin/uvicorn`). Since `.venv/bin/python` resolves to a system/uv binary outside the workspace sandbox, run `.venv/bin/python` gate/check commands and local servers with `BypassSandbox: true` once confirmed blocked by the sandbox, keeping `toolSummary` identical across retries.
- **Prefix-matchable commands:** Invoke binaries directly (`.venv/bin/python scripts/gate_agent_stories.py ...`, `npm --prefix frontend run dev`) without `$(...)`, `eval`, `env` wrappers, or shell `&` backgrounding so user command approvals generalize cleanly.
- **Daemon servers:** Start local dev servers (`uvicorn` on `:8000`, `next dev` on `:3000`) with `IsDaemon: true` and `BypassSandbox: true` (Turbopack PostCSS loaders, `next/font/google`, `/_next/image`, and Firestore ADC all require local socket/network access).
- **Live progress & clarification:** Use `update_steps` + `update_focus` in parallel with tool calls on multi-step work, and use `ask_question` before multi-wave generation or publishing whenever scope, model choice, or stopping point is open.
