# SecureLogin

**A Full-Stack Secure Authentication System**

SecureLogin is a full-stack user authentication application developed using FastAPI and React. It implements secure user registration, password hashing, login authentication, server-side session management, protected routes, and login rate limiting.

The project focuses on applying cybersecurity principles to a practical authentication workflow while maintaining a modular backend architecture and a responsive frontend interface.

## 1. Project Overview

SecureLogin provides a user authentication system where users can create accounts, log in using their credentials, access an authenticated dashboard, maintain sessions across page refreshes, and securely log out.

The application uses Argon2id for password hashing and server-side session management to avoid storing raw session tokens in the database.

### Key Objectives

- Implement secure user registration and authentication.
- Protect user passwords using modern password hashing.
- Implement server-side session management.
- Prevent unauthorized access to protected endpoints.
- Apply login rate limiting to reduce brute-force attempts.
- Build a functional frontend integrated with the backend.
- Validate functionality through automated testing.

## 2. Features

### User Authentication
- User registration with email validation.
- Email normalization to lowercase.
- Password length validation between 12 and 128 characters.
- Secure login and authentication.
- Generic error messages for invalid login credentials.
- Active account verification.

### Password Security
- Argon2id password hashing using `argon2-cffi`.
- Password verification against stored hashes.
- No plaintext password storage.

### Session Management
- Cryptographically secure random session tokens.
- SHA-256 hashing of session tokens before database storage.
- Server-side session validation.
- Session expiration after 24 hours.
- Automatic rejection and deletion of expired sessions.
- Inactive user session invalidation.
- Logout with server-side session deletion.

### Cookie Security
Session cookies use:
- `HttpOnly` to prevent JavaScript access to the session token.
- `SameSite=Lax` to provide cross-site request protection.
- Configurable `Secure` attribute for HTTPS deployments.
- A 24-hour maximum cookie lifetime.

### Login Rate Limiting
- Five login requests per minute per client IP address.
- Implemented using SlowAPI.
- Excess requests receive HTTP 429 responses.

### Frontend
- Registration interface.
- Login interface.
- Authenticated dashboard.
- Session persistence across page refreshes.
- Logout functionality.
- Backend integration through the Vite development proxy.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Backend language | Python 3.12 |
| Backend framework | FastAPI |
| ORM | SQLAlchemy |
| Database | SQLite |
| Password hashing | Argon2id |
| Rate limiting | SlowAPI |
| Data validation | Pydantic |
| Frontend library | React 19 |
| Frontend tooling | Vite 8 |
| Styling | CSS |
| Backend testing | Pytest |
| API testing | HTTPX |
| Version control | Git |

## 4. Project Architecture

The application follows a modular architecture, separating API endpoints, authentication logic, database operations, security utilities, data models and validation schemas.

### Project Structure

```text
SecureLogin/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── dependencies/
│   │   │   │   └── auth.py
│   │   │   └── auth.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── limiter.py
│   │   │   └── security.py
│   │   │
│   │   ├── db/
│   │   │   ├── init_db.py
│   │   │   └── session.py
│   │   │
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   └── user_session.py
│   │   │
│   │   ├── schemas/
│   │   │   └── user.py
│   │   │
│   │   ├── services/
│   │   │   ├── session_service.py
│   │   │   └── user_service.py
│   │   │
│   │   └── main.py
│   │
│   ├── tests/
│   │   ├── test_login.py
│   │   ├── test_rate_limit.py
│   │   ├── test_registration.py
│   │   └── test_session.py
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

### Backend Module Responsibilities

| Module | Responsibility |
|---|---|
| `api/` | Authentication API endpoints |
| `api/dependencies/` | Authentication dependencies for protected routes |
| `core/` | Security configuration, password hashing and rate limiting |
| `db/` | Database connection and initialization |
| `models/` | SQLAlchemy database models |
| `schemas/` | Request and response validation |
| `services/` | User authentication and session-management logic |
| `tests/` | Automated backend tests |

## 5. Database Design

SecureLogin uses SQLite with SQLAlchemy as its ORM.

Two primary database tables are implemented.

### Users Table

Stores user account information.

| Field | Description |
|---|---|
| `id` | Unique user identifier |
| `email` | Unique, normalized email address |
| `password_hash` | Argon2id password hash |
| `is_active` | Account activation status |
| `created_at` | Account creation timestamp |

### User Sessions Table

Stores server-side session information.

| Field | Description |
|---|---|
| `id` | Unique session identifier |
| `token_hash` | SHA-256 hash of the session token |
| `user_id` | Associated user identifier |
| `created_at` | Session creation timestamp |
| `expires_at` | Session expiration timestamp |

The raw session token is not stored in the database. The database stores only its SHA-256 hash.

## 6. Authentication Workflow

### Registration

1. The user submits an email address and password.
2. Pydantic validates the request.
3. The email address is normalized to lowercase.
4. The backend checks whether the email is already registered.
5. The password is hashed using Argon2id.
6. The new user record is stored in SQLite.
7. The API returns the created user's public information without exposing the password hash.

### Login

1. The user submits their email and password.
2. The backend normalizes the email address.
3. The user record is retrieved from the database.
4. The submitted password is verified against the stored Argon2id hash.
5. The backend checks that the account is active.
6. A cryptographically secure random session token is generated.
7. The SHA-256 hash of the token is stored in the database.
8. The original token is returned to the browser through an HTTP-only cookie.

### Session Validation

1. The browser automatically sends the session cookie with applicable requests.
2. The backend retrieves the session token.
3. The token is hashed using SHA-256.
4. The resulting hash is checked against the session record.
5. The backend verifies session expiration and account status.
6. Access is granted only if the session is valid.

### Logout

1. The authenticated user requests logout.
2. The backend identifies the corresponding session.
3. The server-side session record is deleted.
4. The browser's session cookie is cleared.
5. Subsequent requests to protected endpoints are rejected.

## 7. API Documentation

The backend exposes the following REST API endpoints.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Root endpoint |
| GET | `/api/health` | API health check |
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Authenticate a user |
| GET | `/api/auth/me` | Retrieve authenticated user details |
| POST | `/api/auth/logout` | Invalidate the current session |

### Important HTTP Responses

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | User successfully registered |
| 401 | Authentication required or invalid credentials |
| 409 | Duplicate email address |
| 422 | Invalid request data |
| 429 | Login rate limit exceeded |

Interactive API documentation is available through FastAPI Swagger UI at:

`http://127.0.0.1:8000/docs`

## 8. Security Implementation

### Argon2id Password Hashing

Argon2id is used to protect stored passwords. It is designed to make password-cracking attempts computationally and memory intensive.

The application uses the Argon2-CFFI `PasswordHasher` defaults.

### Session Token Protection

Session tokens are generated using Python's `secrets` module. Only their SHA-256 hashes are stored in the database.

This reduces the impact of a database-only disclosure because stored session hashes cannot directly be used as browser session cookies.

### HTTP-Only Cookies

The session cookie is configured with `HttpOnly`, preventing ordinary JavaScript access to its value.

The cookie also uses `SameSite=Lax` and a configurable `Secure` attribute.

### Session Expiration

Sessions expire after 24 hours. Expired sessions are rejected and removed from the database when checked.

### Login Rate Limiting

SlowAPI restricts login attempts to five requests per minute per client IP address, helping reduce automated password-guessing attempts.

### Generic Authentication Errors

Invalid login attempts return a generic message:

`Invalid email or password.`

This avoids explicitly revealing whether an email address exists in the database.

### Database Query Safety

SQLAlchemy ORM queries are used for database operations, reducing exposure to SQL injection through parameterized query handling.

## 9. Installation and Setup

### Prerequisites

- Python 3.12 or compatible version.
- Node.js and npm.
- Git.

### Step 1: Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd SecureLogin
```

Replace `YOUR_REPOSITORY_URL` with the actual GitHub repository URL.

### Step 2: Create the Python Virtual Environment

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Backend Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### Step 4: Start the Backend

From the `backend` directory:

```powershell
python -m uvicorn app.main:app --reload
```

The backend will be available at:

`http://127.0.0.1:8000`

### Step 5: Install Frontend Dependencies

Open another terminal and navigate to the project root:

```powershell
cd frontend
npm install
```

### Step 6: Start the Frontend

```powershell
npm run dev
```

The frontend will be available at:

`http://localhost:5173`

The Vite development server proxies API requests to the FastAPI backend.

## 10. Environment Configuration

The backend supports the `SECURE_COOKIE` environment variable.

For local HTTP development, its default value is `false`, allowing the browser to use the session cookie over localhost HTTP.

For an HTTPS deployment, configure:

```powershell
$env:SECURE_COOKIE = "true"
```

The setting must be configured in the backend server's environment before starting the application.

## 11. Testing and Verification

Automated backend tests are implemented using Pytest and HTTPX.

### Running Backend Tests

From the backend directory:

```powershell
python -m pytest -v
```

### Test Coverage

The current automated test suite includes 14 tests covering:

| Test Area | Tests |
|---|---|
| Successful login | 1 |
| Incorrect password | 1 |
| Nonexistent user login | 1 |
| Login rate limiting | 1 |
| Successful registration | 1 |
| Duplicate email rejection | 1 |
| Email normalization | 1 |
| Invalid email rejection | 1 |
| Short password rejection | 1 |
| Password hashing | 1 |
| Protected endpoint authentication | 1 |
| Session lifecycle | 1 |
| Expired session rejection and deletion | 1 |
| Inactive user session rejection and deletion | 1 |
| **Total** | **14** |

### Latest Backend Test Results

```text
14 passed, 1 warning
```

All 14 backend tests passed during final verification.

A non-blocking Starlette deprecation warning was observed concerning the current use of HTTPX with its test client.

### Frontend Linting

From the frontend directory:

```powershell
npm run lint
```

**Result:** Passed without lint errors.

### Frontend Production Build

```powershell
npm run build
```

**Result:** Successful Vite production build.

The production build completed successfully with 17 modules transformed.

## 12. Production Deployment Considerations

The project is currently configured and tested for local development. Before deploying it for public production use, additional hardening and infrastructure configuration are recommended.

- Enable HTTPS and configure `SECURE_COOKIE=true`.
- Use a production database such as PostgreSQL.
- Use a shared persistent rate-limiting backend, such as Redis, when running multiple workers.
- Introduce database migrations using a migration tool such as Alembic.
- Review CSRF protection and cookie configuration for the production deployment architecture.
- Configure trusted hosts, proxy settings and deployment-specific security headers.
- Store production secrets securely outside source control.
- Configure monitoring, logging, backups and operational security controls.

## 13. Project Outcome

SecureLogin demonstrates the implementation of a full-stack authentication system using modern backend and frontend technologies.

The completed application includes user registration, Argon2id password hashing, login authentication, server-side session management, protected endpoints, session expiration, logout functionality and login rate limiting.

The backend test suite, frontend linting and production build were successfully verified during final testing.

The project provides practical experience in secure authentication design, API development, database integration, session security, frontend-backend integration and automated software testing.

---

**Project:** SecureLogin

**Category:** Full-Stack Cybersecurity / Secure Authentication

**Backend:** FastAPI

**Frontend:** React + Vite

**Database:** SQLite

**Testing:** Pytest, HTTPX, ESLint and Vite Build