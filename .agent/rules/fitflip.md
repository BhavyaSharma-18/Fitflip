# FitFlip Project Conventions & Guardrails

## Core Architecture: Describe Once, Reuse Everywhere
- Uploaded clothing photos are validated, EXIF-stripped, resized (max 1024px longest side, JPEG q80), and sent to the user's configured vision AI provider **exactly once**.
- The structured response is validated/normalised via Pydantic and stored in `Clothing.ai_profile` + denormalised columns.
- **Never call the AI provider from recommendation, filtering, history, or search code paths.** All search, filter, categorisation, recommendation, and history features operate on database reads only (except explicit `POST /api/clothes/{id}/redescribe`).

## Security & Privacy Guardrails
- **Never log, return, or commit API keys, secrets, or user images.** Keep `.env.example` only; never commit `.env` or `media/`.
- User API keys are encrypted at rest with Fernet (`AI_KEY_ENCRYPTION_SECRET` from env), decrypted in memory per request only, and never returned by any API (only `key_last4`).
- Never include user personal data (name, email, city) in AI prompts. Send only the garment image and instruction.
- Users can only access their own resources; return `404` for other users' IDs.
- Enforce `100 requests/min/user` rate limiting on API endpoints.

## Code Quality & Structure
- Keep business logic out of Django views/serializers; put it in dedicated `services.py` or engine modules with unit tests.
- Maintain modular Django apps (`accounts`, `wardrobe`, `ai`, `recommendations`, `history`) using portable ORM features (SQLite default, MySQL 8 via `DATABASE_URL`).
- All user-facing strings in the frontend live in `frontend/src/content/strings.js` — no hard-coded user-facing text in components.
- All colours, typography, spacing, and radii come from `frontend/src/design/tokens.css` and the Tailwind preset — no hard-coded colours or fonts in components.
- Always read `.agent/skills/fitflip-ui-design/SKILL.md` before creating or modifying any screen, component, or style.
- Document any ambiguous or conflicting requirements and their resolution in `docs/decisions.md`.
- Keep `docs/` and `README.md` updated at each milestone.
