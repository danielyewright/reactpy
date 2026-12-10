# ReactPy

FastAPI + PostgreSQL with React, Vite and Bootstrap. Python 3.11+ and Node.js 24+ are required for local development. Docker Engine with Compose v2 is required for containers.

## Development

From the project root on macOS/Linux:

```sh
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r api/requirements-dev.txt
npm ci --prefix web
python dev.py
```

On Windows PowerShell, use `Copy-Item .env.example .env`, `py -m venv .venv`, and `.venv\Scripts\Activate.ps1`; the remaining commands are the same.

The launcher applies migrations, then starts FastAPI with reload and Vite with hot updates. Open http://localhost:5173 and http://localhost:8000/api/docs. Ctrl+C/SIGTERM stops both server trees, waits up to ten seconds, then terminates remaining children. A server failure stops the other server.

SQLite is the default and needs no separate installation: Python includes its driver. The first startup creates `api/reactpy.db`. Relative SQLite database paths always resolve inside `api/`, regardless of the launch directory.

To use a local PostgreSQL installation, create a database and set this in `.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://reactpy:password@localhost:5432/reactpy
```

Run the same `python dev.py` command. The launcher leaves your local database server running when it exits. SQLite and PostgreSQL databases have separate data; changing the URL does not transfer records. Alembic uses SQLite batch migrations for schema changes, but review generated migrations and test PostgreSQL-specific behavior against PostgreSQL before deployment.

## Production

Copy `.env.example` to `.env` and replace the database password. Use URL-safe credentials (letters, digits, hyphens, underscores), because Compose inserts them into a database URL. Root `.env` is read by Compose; it is not copied into images. Compose sets production mode and the internal database hostname automatically.

```sh
docker compose up --build -d
```

Open http://localhost:8080 (or `HTTP_PORT`). One Compose file runs PostgreSQL, a one-shot Alembic migration, FastAPI, and Nginx serving the compiled frontend. Health checks gate startup. Only Nginx is published. API requests use the same origin through Nginx, so CORS configuration is unnecessary. Put an HTTPS reverse proxy in front for internet deployments. Forwarded headers are trusted because the API is reachable only on the private Compose network; revisit this if publishing its port.

```sh
docker compose logs -f
docker compose down
```

Database volumes survive `down`. `down -v` permanently deletes data.

For schema-changing deployments, coordinate migrations with running replicas and back up the database first. Recreate the migration container when redeploying so it runs the current migrations:

```sh
docker compose up --build --force-recreate -d
```

## MVC organization

```text
api/
  routes/         Explicit URL/method → controller mappings
  controllers/    Request handling and HTTP errors
  models/         SQLAlchemy persistence models
  views/          Pydantic JSON input/output contracts
  services/       Business logic and database operations
  migrations/     Alembic schema history
  config.py       Environment settings
  database.py     Engine and request-scoped sessions
  main.py         Application composition and lifecycle
web/
  src/            React application
  vite.config.js  Development API proxy
  nginx.conf      Production API proxy and SPA fallback
```

JSON response schemas are the API's MVC “views”; React owns presentation. No automatic blueprint CRUD, implicit routes, or runtime table creation. The example exposes GET/POST `/api/items` and GET/PUT/DELETE `/api/items/{id}`. List requests accept `offset` and `limit` (maximum 100). The initial frontend displays up to 50 items; add pagination for a real app. `/api/health` is liveness; `/api/ready` verifies database connectivity. API docs are disabled in production.

To add a feature, create its model, input/output views, service and controller, register explicit routes, then generate and review a migration:

```sh
cd api
alembic revision --autogenerate -m "add feature"
alembic upgrade head
```

The API reads `APP_NAME`, `ENVIRONMENT`, and `DATABASE_URL` from the project-root `.env`; all three are required and have no hardcoded defaults. Development also requires `API_HOST`, `API_PORT`, `WEB_HOST`, and `WEB_PORT`; Compose requires `HTTP_PORT`. The browser title uses `APP_NAME` (at build time in production). Only this public name is passed to the frontend image build. Environment process variables override `.env`. Frontend secrets must never use `VITE_*`: those values are public build-time data. The sample uses relative `/api` URLs and needs no frontend environment variables. Authentication and authorization are intentionally left for the app's requirements; protect the sample CRUD before exposing private data.

## Verification

```sh
python -m pytest api/tests
npm run build --prefix web
```

The API tests use dependency-overridden SQLite for HTTP/validation behavior. They do not replace PostgreSQL migration and deployment checks. To smoke-test PostgreSQL, configure a local PostgreSQL URL and launch development, then create, update and delete an example item through `/api/docs` or the UI.
