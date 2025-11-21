# FastAPI Base Setup

Production-minded FastAPI boilerplate featuring configuration via Pydantic settings, async SQLAlchemy with MySQL, structured logging, and modular routers (health + user CRUD out of the box).

---

## 1. Prepare a virtual environment

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
which python  # should point to backend/.venv/bin/python
echo "*" > .venv/.gitignore  # keep the venv out of git
```

Deactivate any time with `deactivate`.

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

Installed tooling:

- `fastapi[standard]`, `uvicorn[standard]`
- `sqlalchemy>=2.0`, `asyncmy` (async MySQL driver)
- `passlib[bcrypt]` for password hashing
- `pydantic-settings`, `python-dotenv`, `alembic`

## 3. Configure environment variables

```bash
cp backend/env.example backend/.env
```

Key settings (all available in `.env`):

| Variable       | Description                                               |
| -------------- | --------------------------------------------------------- |
| `APP_NAME`     | Title shown in docs / OpenAPI                             |
| `API_PREFIX`   | Versioned API mount point (`/api/v1` by default)          |
| `ENVIRONMENT`  | `local`, `staging`, `production`, ...                     |
| `RUN_DB_INIT`  | Auto-create tables on startup (dev convenience)           |
| `DB_HOST/PORT` | MySQL location (defaults to `127.0.0.1:3306`)             |
| `DB_USER/PASSWORD/NAME` | Database credentials                             |
| `DB_ECHO`      | Set `True` to log SQL statements                          |

## 4. Provision MySQL

Use an existing MySQL instance or start one via Docker:

```bash
docker run -d \
  --name fastapi-mysql \
  -e MYSQL_ROOT_PASSWORD=supersecret \
  -e MYSQL_DATABASE=fastapi \
  -e MYSQL_USER=fastapi \
  -e MYSQL_PASSWORD=fastapi \
  -p 3306:3306 \
  mysql:8.0
```

Update `.env` if you choose different credentials.

> Tip: Leave `RUN_DB_INIT=True` in local/dev so the app creates tables automatically. In production, disable it and manage schema via Alembic migrations:
> ```bash
> alembic init migrations
> # configure sqlalchemy.url to use Settings().sync_database_uri
> # (install mysqlclient or mysql-connector-python for sync migrations)
> alembic revision --autogenerate -m "create users"
> alembic upgrade head
> ```

## 5. Launch the API

```bash
cd backend
uvicorn app.main:app --reload
# or
fastapi dev app/main.py
```

Health check:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

User CRUD:

```bash
# Create
curl -X POST http://127.0.0.1:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{"email":"jane@example.com","full_name":"Jane Doe","password":"Sup3rSecret!"}'

# List
curl http://127.0.0.1:8000/api/v1/users
```

FastAPI automatically serves interactive docs at `/docs` (Swagger UI) and `/redoc` when `DEBUG=True`.

---

## Project layout

```
backend/
├── app/
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py        # Collects routers
│   │   ├── deps.py            # Shared dependencies (settings, DB session)
│   │   └── routes/
│   │       ├── health.py      # Liveness probe
│   │       └── users.py       # Async CRUD endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py          # Pydantic Settings + DB URI helpers
│   │   ├── logging.py         # Structured logging config
│   │   └── security.py        # Password hashing helpers
│   ├── crud/                  # Database interaction layer
│   ├── db/                    # SQLAlchemy base, session, init helpers
│   ├── models/                # ORM models (User)
│   ├── schemas/               # Pydantic models (UserCreate/UserRead/etc.)
│   └── main.py                # Application factory & lifespan hook
├── env.example                # Sample environment variables
├── main.py                    # Uvicorn entrypoint (imports app)
├── examples.py                # Standalone FastAPI examples
└── requirements.txt
```

Design highlights:

- `create_app()` wires logging, routers, and lifespan tasks (DB init).
- Settings are cached (`get_settings`) and injectible via FastAPI dependencies.
- Async SQLAlchemy session + dependency keeps MySQL access non-blocking.
- Passwords are hashed with bcrypt before persisting.
- Routers are modular; adding a new feature only requires creating a router module, exporting it from `app/api/routes`, and FastAPI auto-mounts it under `API_PREFIX`.

---

## Extending the API

1. Create a router under `app/api/routes/`, e.g. `items.py`.
2. Export it in `app/api/routes/__init__.py`.
3. FastAPI picks it up via `app/api/__init__.py`.
4. Define SQLAlchemy models + Pydantic schemas under `app/models` & `app/schemas`.
5. Add CRUD helpers under `app/crud` to keep routes thin.

Need more complex domains? Consider:

- Layered services (`app/services/`) for business logic
- Background jobs (Celery / RQ) triggered from routes
- Alembic migrations checked into version control
- pytest-based API + integration tests

---

## Additional notes

- `examples.py` shows extra FastAPI patterns; run with `uvicorn examples:app --reload --app-dir backend`.
- For production, set `DEBUG=False`, disable `RUN_DB_INIT`, point the settings to managed infrastructure, and run behind a process manager (e.g., `uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4`).
- Add automated tests under `backend/tests/` and wire them into CI for consistent quality.

Happy building!