# Contributing to Snapdex

Thanks for your interest in improving Snapdex.

## Getting started

1. Fork and clone the repository.
2. Follow the local development instructions in [README.md](README.md#local-development).
3. Create a branch from `main` for your change.

## Development setup

Backend:

```bash
uv sync --extra dev
uv run --extra dev pytest
uv run --extra dev ruff check .
uv run --extra dev ruff format --check .
```

Web:

```bash
cd web
npm ci
npm run typecheck
npm run lint
npm run build
```

## Pull requests

- Keep changes focused and describe the problem and solution.
- Add or update tests for behavior changes.
- Run the backend and web checks above before opening a PR.
- Update the README when changing configuration, environment variables, or user-facing behavior.
- Do not commit `.env` files, API keys, screenshots, or other personal data.

## Reporting issues

Use GitHub Issues for bugs and feature requests. Include logs, reproduction steps, and your platform details when relevant. Report security issues privately as described in [SECURITY.md](SECURITY.md).
