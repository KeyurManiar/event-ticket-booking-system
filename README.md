# Eventora — Event Ticket Booking System

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React-61DAFB)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1)
![Tests](https://img.shields.io/badge/Automated%20tests-162-green)
![CI](https://github.com/KeyurManiar/event-ticket-booking-system/actions/workflows/ci.yml/badge.svg)

A full-stack event ticket booking application developed for the **Incubyte Software Craftsperson Apprentice Assessment**. Eventora enables customers to discover events, reserve tickets and manage bookings, while administrators manage events and ticket availability.

The project emphasizes test-driven development, readable code, separation of concerns, persistent storage and transactional correctness.

## Features

### Customer
- Register and sign in using JWT authentication.
- Browse upcoming events and view ticket prices and availability.
- Search by event name, venue, category, date range and price range.
- Book tickets and view booking history.
- Cancel eligible bookings before the event begins.
- View sold-out events without being able to book unavailable tickets.

### Administrator
- Create, edit and delete events.
- Manage available seats through a dedicated seat allocation operation.
- View upcoming event counts, available seats and sold-out events.
- Access administrative operations through role-based authorization.

### Business rules
- Event codes are unique.
- Ticket quantities must be positive whole numbers and cannot exceed available seats.
- Booking and cancellation update seat availability atomically.
- Bookings preserve the total price at the time of purchase.
- Past events cannot be booked or have bookings cancelled.
- Only the booking owner can cancel a booking; repeat cancellations are rejected.
- Events with confirmed bookings cannot be deleted. Soft deletion preserves historical references.
- Editing event details does not overwrite available seats.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, Vite, Tailwind CSS, Axios, React Router |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy, Psycopg |
| Migrations | Alembic |
| Authentication | JWT, Argon2 password hashing |
| Backend testing | Pytest, pytest-cov, HTTPX |
| Frontend testing | Vitest, React Testing Library, jsdom |
| Code quality | ESLint, Git |

## Architecture

```mermaid
flowchart TD
    UI[React SPA] --> API[FastAPI routers]
    API --> AUTH[Authentication and authorization]
    API --> S[Business services]
    S --> R[Repositories]
    R --> ORM[SQLAlchemy models]
    ORM --> DB[(PostgreSQL)]
```

Routers handle HTTP requests and responses. Pydantic schemas validate input and define response contracts. Services implement business rules and transaction boundaries. Repositories encapsulate database queries. The frontend separates API clients, authentication state, reusable components and pages.

## Project structure

```text
event-ticket-booking-system/
├── backend/
│   ├── app/
│   │   ├── core/          # Configuration, database, security
│   │   ├── models/        # SQLAlchemy entities
│   │   ├── schemas/       # Request and response validation
│   │   ├── repositories/  # Database access
│   │   ├── services/      # Business logic
│   │   ├── routers/       # API endpoints
│   │   └── main.py
│   ├── alembic/           # Database migrations
│   ├── scripts/           # Administrator setup
│   ├── tests/             # Backend automated tests
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── tests/
│   │   ├── utils/
│   │   └── App.jsx
│   ├── .env.example
│   └── package.json
├── prompts/               # AI conversation records
├── reports/               # Test and coverage reports
├── screenshots/           # Application screenshots
└── README.md
```

## Getting started

### Prerequisites

- Git
- Python 3.13 (development version)
- Node.js compatible with the installed Vite version (developed with Node.js 26)
- npm
- PostgreSQL (developed with PostgreSQL 18)

### 1. Clone the repository

```bash
git clone https://github.com/KeyurManiar/event-ticket-booking-system.git
cd event-ticket-booking-system
```

### 2. Create PostgreSQL databases

Using pgAdmin or the PostgreSQL SQL shell, execute:

```sql
CREATE DATABASE eventora_db;
CREATE DATABASE eventora_test_db;
```

The test database must be separate from the application database. Backend tests create and drop tables in `eventora_test_db`.

### 3. Configure the backend

Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On Linux/macOS, use `python3 -m venv .venv`, `source .venv/bin/activate` and `cp .env.example .env` instead.

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Update `backend/.env` with your local configuration:

```dotenv
APP_NAME=Eventora
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/eventora_db
TEST_DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/eventora_test_db
SECRET_KEY=YOUR_GENERATED_SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]
```

Replace placeholders with your own values. URL-encode special characters in database passwords. Never commit actual `.env` files.

Apply migrations and create an administrator account:

```bash
python -m alembic upgrade head
python -m scripts.create_admin
```

Follow the interactive prompts to choose administrator credentials. Public registration creates regular customer accounts only.

Start the backend:

```bash
python -m uvicorn app.main:app --reload
```

- API: http://localhost:8000/api
- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

### 4. Configure the frontend

In a separate terminal, from the repository root:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
```

On Linux/macOS use `cp .env.example .env`.

Set `frontend/.env`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000/api
```

Start the frontend:

```bash
npm run dev
```

Open http://localhost:5173. Sign in with the administrator account to create events, or register a regular account to book tickets.

## API reference

All event and booking endpoints require a valid Bearer token. Administrative endpoints additionally require the admin role.

| Method | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/api/health` | Public | Health check |
| POST | `/api/auth/register` | Public | Register customer |
| POST | `/api/auth/login` | Public | Obtain access token |
| GET | `/api/auth/me` | Authenticated | Current user profile |
| GET | `/api/events` | Authenticated | List upcoming events |
| GET | `/api/events/search` | Authenticated | Search and filter events |
| POST | `/api/events` | Admin | Create event |
| PUT | `/api/events/{id}` | Admin | Update event details |
| DELETE | `/api/events/{id}` | Admin | Delete event |
| POST | `/api/events/{id}/add-seats` | Admin | Increase seat availability |
| POST | `/api/events/{id}/book` | Authenticated | Book tickets |
| GET | `/api/bookings/me` | Authenticated | View own bookings |
| POST | `/api/bookings/{id}/cancel` | Booking owner | Cancel booking |

Example booking request:

```json
{"tickets": 2}
```

Example additional seat request:

```json
{"seats": 50}
```

Search supports `name`, `venue`, `category`, `start_date`, `end_date`, `min_price` and `max_price`. Dates sent to the API must include timezone information. Swagger UI provides interactive request and response schemas.

## Database design

```mermaid
erDiagram
    USER ||--o{ BOOKING : makes
    EVENT ||--o{ BOOKING : receives
    USER {
        int id PK
        string name
        string email UK
        string password_hash
        string role
        datetime created_at
    }
    EVENT {
        int id PK
        string event_code UK
        string name
        string venue
        string category
        datetime event_datetime
        decimal ticket_price
        int seats_available
        boolean is_deleted
    }
    BOOKING {
        int id PK
        int user_id FK
        int event_id FK
        int tickets
        decimal total_price
        datetime booking_datetime
        string status
    }
```

PostgreSQL provides persistent storage, uniqueness constraints, foreign keys and transaction support. Monetary values use decimal database columns rather than floating-point storage.

## Preventing overbooking

The booking service uses PostgreSQL row-level locking (`SELECT FOR UPDATE`) to serialize competing changes to the same event. Availability is checked while holding the lock, and booking creation and seat reduction are committed in one transaction. Failed operations are rolled back.

Cancellation restores seats and updates booking status within a transaction. A consistent event-first locking order is used for operations that lock both events and bookings.

For example, when two customers each request four tickets for an event with five available seats, only one request can succeed. Concurrent booking and cancellation tests verify these scenarios.

## Test-driven development

The development workflow follows **Red → Green → Refactor**:

1. Write a test describing the expected behaviour.
2. Run the test before implementing the feature and observe the failure.
3. Implement the behaviour and run the tests again.
4. Refactor while preserving passing tests.

The Git history records incremental test and implementation commits. Tests cover authentication, authorization, event management, filtering, booking rules, cancellation, concurrency and frontend interactions.

### Latest recorded automated test results

| Suite | Passing tests |
| --- | ---: |
| Backend | 118 |
| Frontend | 44 |
| Total | **162** |

An earlier backend run recorded 95% combined statement/branch coverage with 114 tests. Regenerate coverage for the final version rather than treating that earlier figure as the final result. The latest recorded frontend production build passed.

### Run backend tests

From `backend/`, with the virtual environment active and the test database configured:

```bash
python -m pytest -q
```

Generate coverage and machine-readable test results:

```bash
python -m pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=html:../reports/backend-coverage --junitxml=../reports/backend-tests.xml
```

### Run frontend tests and quality checks

From `frontend/`:

```bash
npm test
npm run lint
npm run build
```

Generate a frontend test report:

```bash
npm test -- --reporter=junit --outputFile=../reports/frontend-tests.xml
```

## Application screenshots

Capture the actual running application and save the images in `screenshots/` using these filenames before submission.

| Screen | Screenshot |
| --- | --- |
| Login | [Login](screenshots/login.png) |
| Registration | [Registration](screenshots/register.png) |
| Event discovery | [Events dashboard](screenshots/events.png) |
| Ticket booking | [Booking dialog](screenshots/booking.png) |
| Booking history | [My bookings](screenshots/my-bookings.png) |
| Administration | [Admin dashboard](screenshots/admin-dashboard.png) |
| Event creation | [Create event](screenshots/create-event.png) |

## Design decisions and future improvements

- Separate administrative seat allocation from event editing to avoid overwriting availability after concurrent bookings.
- Preserve booking history through soft deletion and prevent deletion of events with confirmed bookings.
- Use backend authorization as the security boundary; frontend route protection improves navigation but does not replace server-side checks.
- Use local storage for JWTs for simplicity in this assessment. A production version should evaluate secure HttpOnly cookies and appropriate CSRF protections.
- Future improvements include pagination, idempotency keys, structured logging, rate limiting, automated browser-level tests and deployment monitoring.
- The administrator dashboard currently lists upcoming events, rather than providing a separate historical event management view.

## My AI Usage

**Tool used:** OpenAI ChatGPT.

ChatGPT was used extensively as a development assistant throughout this assessment, including generating and explaining substantial portions of the implementation and tests. Its assistance included:

- Interpreting requirements and planning the implementation in incremental phases.
- Designing the FastAPI, PostgreSQL and React architecture.
- Drafting backend and frontend tests before implementing features.
- Generating and explaining models, schemas, repositories, services, routers and React components.
- Exploring transaction boundaries, row-level locking and concurrent booking scenarios.
- Troubleshooting environment setup, dependency issues, frontend errors and lint diagnostics.
- Drafting Git commit messages, documentation and project setup instructions.

I worked through the implementation step by step, ran the supplied tests and builds locally, and shared the results with ChatGPT to identify issues and guide subsequent changes. AI-generated code was not assumed to be correct merely because it was generated; automated tests and local execution were used to evaluate its behaviour.

### Reflection

AI assistance accelerated implementation and helped explain unfamiliar concepts, particularly database transactions, authentication and reusable frontend components. The process also demonstrated the importance of verifying generated suggestions against actual test results and understanding the trade-offs behind implementation decisions. Passing tests are useful evidence but do not guarantee that every production scenario is covered.

### AI conversation records

The `prompts/` directory is the designated location for the original AI conversation records used during development. Include the complete required exports or accessible share links before submission, with permitted sensitive information redacted. AI-assisted commits use the following co-author trailer:

```text
Co-authored-by: ChatGPT <AI@users.noreply.github.com>
```

## Author

**Keyur Maniar**

GitHub: [KeyurManiar](https://github.com/KeyurManiar)

Developed for the Incubyte Software Craftsperson Apprentice Assessment.
