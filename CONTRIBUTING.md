# Contributing

Thank you for helping improve Indian Empires. Contributions to the application, quality detectors, tests, accessibility, documentation, and reproducible evaluation tooling are welcome.

## Before you start

1. Read the [architecture overview](docs/ARCHITECTURE.md).
2. Copy `.env.example` to `.env` and use your own development credentials.
3. Never commit API keys, Firebase Admin credentials, Cloud Run environment files, private agent transcripts, or unpublished story assets.
4. Respect the split license: code is MIT-licensed, while story text and illustrations remain covered by [CONTENT-LICENSE.md](CONTENT-LICENSE.md).

## Development

Backend:

```bash
cd backend
uv sync
uv run pytest
```

Frontend:

```bash
cd frontend
npm install
npm run typecheck
npm test -- --run --passWithNoTests
npm run build
```

## Pull requests

- Keep changes focused and explain the behavior being changed.
- Add or update tests for user-facing behavior and pipeline contracts.
- Do not weaken authentication, rate limits, content disclaimers, or secret handling for convenience.
- For story-quality detector changes, include a positive example and a false-positive regression test.
- For UI changes, check mobile, tablet, and desktop layouts and keyboard interaction.
- Describe any model/provider assumptions; do not silently make a paid provider mandatory.

## Reporting story-quality issues

Please identify the story, page, exact phrase or plot beat, and the failure mode. Useful reports distinguish historical uncertainty from fictional invention and explain why the issue harms continuity, voice, plausibility, accessibility, or the reader's trust.
