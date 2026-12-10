# FitFlip Architectural & Implementation Decisions

## 1. SRS PDF Not Present in Workspace
- **Context**: `docs/FitFlip_SRS.pdf` was not present in the workspace at project start.
- **Decision**: Proceed using the detailed MVP Master Prompt brief as the primary specification (per Section 0: "Where this brief and the SRS differ, this brief wins"). All MVP schemas, thresholds, weights, and endpoints are fully specified in the brief.

## 2. Database & Environment
- **Decision**: Default to SQLite (`db.sqlite3`) for local development and automated tests, while supporting MySQL 8 via `DATABASE_URL` using `dj-database-url` and portable Django ORM features only.

## 3. Password Reset & Email Backend
- **Decision**: Use Django's `PasswordResetTokenGenerator` with `django.core.mail.backends.console.EmailBackend` in development and SMTP via environment variables in production. In `DEBUG` / test mode, the password reset endpoint logs the reset token/link to the console and does not expose the token in the HTTP response (preserving security).

## 4. AI Key Encryption
- **Decision**: Encrypt user-supplied AI provider keys with `cryptography.fernet.Fernet` using `AI_KEY_ENCRYPTION_SECRET` from environment variables (with a deterministic dev fallback only when `DEBUG=True` and env var is unset, never in production).
