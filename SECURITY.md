# Security Policy

## Reporting a vulnerability

Please do not open a public issue for vulnerabilities involving authentication bypass, private user data, service credentials, Firestore or Storage rules, rate-limit bypass, or unpublished content. Contact the repository owner privately through the security-reporting option on the GitHub repository.

Include the affected component, reproduction steps, impact, and any suggested mitigation. Do not access data that does not belong to you.

## Secret handling

- Keep `.env`, `fire.json`, service-account files, real Cloud Build configuration, and `backend/cloudrun.env.yaml` out of Git.
- Use Application Default Credentials locally and managed service identities in Cloud Run where possible.
- Treat Firebase web configuration as public identifiers, not authorization; enforce authorization in Security Rules and the backend.
- Keep provider keys server-side. Never expose Sarvam, Ollama, Gemini, or administrative keys through `NEXT_PUBLIC_*` variables.
- Rotate a credential immediately if it is committed, logged, or included in a screenshot.

## Supported version

Security fixes are applied to the current `main` branch. This project is under active development and does not currently maintain older release branches.
