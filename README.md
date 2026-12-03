# Ticket Reservation API

A backend API for reserving seats at events, built with Django REST Framework and PostgreSQL.

Users can browse venues, events and seats, then reserve a seat for an event. A new reservation is held as `PENDING` for 10 minutes. If it is not confirmed in time, the seat becomes available again.

## Features

- JWT authentication (register, login, token refresh)
- Venues, events and seats with read access for everyone and write access for admins only
- Reservation API where the user is taken from the token, never from the request body
- Validation rules:
  - the seat must belong to the venue of the chosen event
  - a seat with an active reservation (`CONFIRMED`, or `PENDING` and not yet expired) cannot be reserved again
- Each user can only see their own reservations
- Pagination on list endpoints
- Interactive API docs (Swagger UI)
- Automated tests

## Tech stack

Python 3.13, Django, Django REST Framework, PostgreSQL 16, Docker Compose, SimpleJWT, drf-spectacular

## Getting started

### 1. Clone and set up the environment

```bash
git clone https://github.com/zarashine/ticket-reservation-api.git
cd ticket-reservation-api
python -m venv .venv
```

Activate the environment:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in the values:

```
SECRET_KEY=
DEBUG=True

POSTGRES_DB=ticket_db
POSTGRES_USER=ticket_user
POSTGRES_PASSWORD=
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
```

You can generate a secret key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 3. Start the database

```bash
docker compose up -d
```

### 4. Run migrations and start the server

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API is now available at `http://127.0.0.1:8000/api/`.

## API overview

| Method    | Endpoint              | Description                   | Access                     |
| --------- | --------------------- | ----------------------------- | -------------------------- |
| POST      | `/api/auth/register/` | Create an account             | Public                     |
| POST      | `/api/auth/login/`    | Get access and refresh tokens | Public                     |
| POST      | `/api/auth/refresh/`  | Get a new access token        | Public                     |
| GET, POST | `/api/venues/`        | List or create venues         | Read: public, write: admin |
| GET, POST | `/api/events/`        | List or create events         | Read: public, write: admin |
| GET, POST | `/api/seats/`         | List or create seats          | Read: public, write: admin |
| GET       | `/api/reservations/`  | List your own reservations    | Authenticated              |
| POST      | `/api/reservations/`  | Reserve a seat                | Authenticated              |

Interactive documentation: `http://127.0.0.1:8000/api/docs/`

Authenticated requests need this header:

```
Authorization: Bearer <access_token>
```

## Running the tests

```bash
python manage.py test
```

## Design decisions

- **PostgreSQL over SQLite.** The core of this project is handling concurrent reservations, and that behavior has to be tested on the database used in production.
- **Seats belong to a venue, not to an event.** A physical seat is the same for every event held in that venue. Whether it is taken depends on the reservations for a specific event, so seat status is derived from the `Reservation` table instead of being stored on `Seat`.
- **Unique seat numbers per venue** are enforced by a database constraint, not only in application code.
- **`PROTECT` on reservation foreign keys.** Events and seats that have reservations cannot be deleted by accident.
- **Expiry checked at validation time.** An expired `PENDING` reservation does not block a seat, even before a background job marks it as `EXPIRED`.
- **Secrets live in `.env`**, which is never committed.

## Known limitations and roadmap

The availability check currently uses a read-then-write pattern, so two simultaneous requests for the same seat can both pass validation. Fixing this is the next milestone.

- [x] Models, admin, PostgreSQL with Docker
- [x] JWT authentication and permissions
- [x] Reservation API with validation
- [x] Pagination, API docs and tests
- [ ] Reproduce the double-booking race condition with a concurrency test
- [ ] Fix it with transactions and row locking (`select_for_update`)
- [ ] Idempotent reservation requests
- [ ] Background job (Celery and Redis) to mark expired reservations
- [ ] Caching and query optimization (N+1)
- [ ] CI with GitHub Actions
- [ ] Deployment
