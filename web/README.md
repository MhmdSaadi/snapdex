# Shot Agent web interface

Next.js 16 + shadcn/ui (UI SDK base, `sera` style, `mist` theme) frontend for the Screenshot Agent. It reads data from the FastAPI service through server-side requests and proxies screenshot images through `/image/[key]`.

## Local development

Start the backend from the repository root, then run the web app:

```bash
docker compose up -d db app
cd web
BACKEND_URL=http://localhost:8000 npm run dev
```

The FastAPI service is internal-only in Compose, so use `docker compose run --rm -p 8000:8000 app` or a local Python environment if you need it on the host.

## Production

From the repository root:

```bash
docker compose up -d --build
```

The UI is served at `http://localhost:${APP_PORT:-8080}`.

## Useful commands

```bash
npm run typecheck
npm run lint
npm run build
npx shadcn@latest add <component>
npx shadcn@latest info --json
```

Before changing shadcn components, follow the installed skills in `../.agents/skills/shadcn` and `../.agents/skills/ui-sdk`, and read the UI SDK docs in `node_modules/@ui-sdk/react/docs/llms.txt`.
