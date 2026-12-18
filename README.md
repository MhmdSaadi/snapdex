<p align="center">
  <img src="docs/logo.png" alt="Snapdex logo" width="112" height="112" />
</p>

<h1 align="center">Snapdex</h1>

<p align="center">
  <a href="https://github.com/MhmdSaadi/snapdex/actions/workflows/ci.yml"><img src="https://github.com/MhmdSaadi/snapdex/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT" /></a>
</p>

Snapdex is a self-hosted screenshot organizer. It watches a folder of screenshots, uses a vision model to understand each image, files related screenshots into topic groups, and turns each group into reusable notes. A small web library lets you browse categories and topics, inspect the screenshots behind each note, and generate longer summaries on demand.

By default everything runs locally with [Ollama](https://ollama.com/). You can also point it at DeepSeek for hosted inference.

![Snapdex library](docs/screenshot.png)

## How it works

1. Screenshots arrive in a folder on your machine (for example `~/Screenshots`).
2. The FastAPI backend scans that folder on a schedule (or when you press **Scan now**).
3. Each new image is described by a vision model and assigned a `Category/Topic` group. Related groups are consolidated, and each topic is summarized.
4. Screenshot files are moved into an `Organized/<category>/<topic>/` folder inside the screenshot root.
5. The Next.js web interface reads the library from the backend and proxies images through `/image/[key]`.

Screenshots are identified by a content hash, so renamed or duplicated files are not processed twice. Edited screenshots are treated as new, and deleted screenshots are removed from the library on the next complete scan.

## Features

- **Automatic grouping** — screenshots are grouped into categories and topics, with AI-assisted merging of duplicate or closely related groups
- **Short and long summaries** — each topic gets a short summary, and you can generate cached medium or normal-length summaries from the library
- **Local-first AI** — use Ollama with a vision model such as `qwen3-vl:8b`, or set `AI_PROVIDER=deepseek` with an API key
- **File organization** — screenshots are sorted into `Organized/<category>/<topic>` folders instead of being left in one flat folder
- **Web library** — search, category navigation, image visibility toggle, scan controls, schedule settings, and light/dark themes
- **Background scanning** — scans run on a configurable interval, and a manual scan can be triggered from the UI
- **Re-analysis CLI** — re-run AI analysis over the existing library when you change models or prompts

## Requirements

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Docker Compose is used to run Postgres, the backend, and the web UI)
- Either:
  - [Ollama](https://ollama.com/) running on the host, or
  - a DeepSeek API key
- For local development outside Docker: Python 3.12 with [uv](https://docs.astral.sh/uv/), and Node.js 24 with npm

## Quick start

### 1. Choose a screenshot folder

The setup below is for macOS. On other systems, point `SCREENSHOT_DIR` at any folder you want Snapdex to watch.

```bash
mkdir -p ~/Screenshots
defaults write com.apple.screencapture location ~/Screenshots
killall SystemUIServer
```

### 2. Install Ollama and pull a vision model

Install [Ollama](https://ollama.com/) and pull the default model:

```bash
ollama pull qwen3-vl:8b
```

Ollama runs on the host, and the backend container reaches it through `OLLAMA_BASE_URL=http://host.docker.internal:11434/v1`.

### 3. Configure environment

```bash
cp .env.example .env
```

Set at least `SCREENSHOT_DIR`, `POSTGRES_PASSWORD`, and (if needed) `APP_PORT`. See [Configuration](#configuration) for all options.

### 4. Start the stack

```bash
docker compose up -d --build
```

This starts Postgres, the FastAPI backend, and the Next.js web interface. Only the web interface is exposed on the host, bound to `127.0.0.1:${APP_PORT:-8080}`; the backend stays on the internal Compose network. The web container waits for the backend health check before starting.

Open [http://localhost:8080](http://localhost:8080) (or the `APP_PORT` you configured).

Logs:

```bash
docker compose logs -f app web
```

### Using DeepSeek instead of Ollama

In `.env`, set:

```dotenv
AI_PROVIDER=deepseek
DEEPSEEK_API_KEY=your-api-key
```

Then restart the backend:

```bash
docker compose up -d
```

## Configuration

All settings live in `.env` (see `.env.example`). `.env` is git-ignored.

| Variable | Default | Description |
| --- | --- | --- |
| `AI_PROVIDER` | `ollama` | AI provider: `ollama` or `deepseek` |
| `OLLAMA_MODEL` | `qwen3-vl:8b` | Vision model served by Ollama |
| `OLLAMA_BASE_URL` | `http://host.docker.internal:11434/v1` | Ollama OpenAI-compatible endpoint |
| `DEEPSEEK_MODEL` | `deepseek-flash` | DeepSeek model name |
| `DEEPSEEK_API_KEY` | — | Required when `AI_PROVIDER=deepseek` |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com` | DeepSeek API base URL |
| `SCREENSHOT_DIR` | — | Host folder mounted into the backend container at `/screenshots` |
| `SCREENSHOT_ROOT` | `/screenshots` | Folder inside the container that is scanned and organized |
| `ALLOWED_ORIGINS` | localhost origins on ports 8000 and 8080 | Comma-separated origins allowed to send mutating requests to the backend |
| `APP_PORT` | `8080` | Host port for the web interface (always bound to `127.0.0.1`) |
| `SCAN_HOURS` | `24` | Initial scan interval in hours; can be changed later from the UI |
| `POSTGRES_PASSWORD` | — | Password for the Postgres container; set to a strong value |
| `DATABASE_URL` | set by Compose | Backend database URL; Compose builds it from `POSTGRES_PASSWORD` |

## Local development

### Backend

The backend requires Postgres because it uses Postgres-specific column types. Start the database with Compose:

```bash
docker compose up -d db
```

Create a local `.env` (or export variables) and run the backend on the host. For example:

```bash
uv sync --extra dev
DATABASE_URL=postgresql://postgres:$POSTGRES_PASSWORD@localhost:5432/postgres \
  uv run uvicorn app.main:app --reload --port 8000
```

The `db` service does not publish port 5432 by default. Add a `ports` mapping temporarily if you run the backend locally and need to reach it.

Alternatively, run the backend inside Compose while publishing its port:

```bash
docker compose run --rm -p 8000:8000 app
```

### Web

The web app proxies API calls and images to the backend using `BACKEND_URL` (default `http://localhost:8000`):

```bash
cd web
npm ci
BACKEND_URL=http://localhost:8000 npm run dev
```

### Re-analyze the library

Re-run AI analysis over existing screenshots, for example after changing models or prompts:

```bash
docker compose exec app uv run --no-sync python -m app.reanalyze
```

This moves files if their topics change and marks affected topics for regeneration.

## API

The FastAPI backend is internal in Compose and exposed to the web UI through server-side requests. The Next.js app proxies `/api/health` and `/image/[key]`.

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Database health check |
| `GET` | `/api/overview` | Full library: topics, categories, stats, scan state, errors |
| `POST` | `/api/scan` | Start a background scan if one is not already running |
| `PUT` | `/api/settings` | Update the scan interval in hours (1–168) |
| `POST` | `/api/topics/{topic_id}/summary` | Generate or return a cached summary (`medium` or `normal`) |
| `GET` | `/image/{key}` | Serve a screenshot by its content hash |

Mutating requests (`POST`, `PUT`, etc.) are rejected with `403` unless the `Origin` header is absent or listed in `ALLOWED_ORIGINS`.

## Privacy and security

- **Images are sent only to your configured AI provider.** With Ollama, processing stays on your machine. With DeepSeek, images and prompts are sent to the DeepSeek API.
- **Screenshots stay in your folder.** The backend reads `SCREENSHOT_DIR` and moves processed files into `Organized/` inside it.
- **Local-only by default.** The web interface binds to `127.0.0.1`, Postgres is not published, and the API is not exposed on the host.
- **No authentication.** Snapdex is designed for single-user local use. Do not expose it to the public internet without adding authentication and network restrictions in front of it.
- **Validate before exposing.** `ALLOWED_ORIGINS` only restricts browser-originated mutating requests; it is not an authentication mechanism.

## Project structure

```text
app/
  main.py            FastAPI setup, origin middleware, lifespan
  core/              environment config, SQLModel engine/session, background task helpers
  models/            SQLModel database entities (Topic, Shot, Setting)
  schemas/           HTTP request/response models by feature
  routes/            thin API endpoints
  services/          scan, summary, library, and background workflows
  repositories/      SQLModel data access by table
  agents/            AI agents, prompts, output models, image helpers
  reanalyze.py       CLI entrypoint for re-analysis

web/
  app/               Next.js routes, pages, and image/health proxies
  features/library/  library UI, actions, hooks, API client, types
  services/          backend HTTP transport
  components/ui/     shadcn UI primitives
  lib/               formatting and shared utilities

tests/               backend service and route tests
.agents/             vendored agent skills (see skills-lock.json)
```

## Testing and checks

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

## Limitations and roadmap

- Single-user, unauthenticated local app
- Database schema is created with `SQLModel.metadata.create_all`; there are no migrations yet
- The quick-start screenshot commands are macOS-specific; the app itself runs anywhere Docker does
- Topic merging and summaries are AI-generated and can occasionally be imperfect

## Credits

- UI built with [Next.js](https://nextjs.org/) and [shadcn/ui](https://ui.shadcn.com/) on top of [UI SDK](https://ui-sdk.dev/docs)
- Backend built with [FastAPI](https://fastapi.tiangolo.com/), [SQLModel](https://sqlmodel.tiangolo.com/), and [pydantic-ai](https://ai.pydantic.dev/)
- Icons from [Remix Icon](https://remixicon.com/)
- Vendored skills in `.agents/skills` come from [shadcn-ui/ui](https://github.com/shadcn-ui/ui) and [vercel-labs/ui](https://github.com/vercel-labs/ui), recorded in `skills-lock.json`, and retain their upstream terms

## License

Snapdex is released under the [MIT License](LICENSE).
