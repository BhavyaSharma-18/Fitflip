# FitFlip MVP

An AI-powered digital wardrobe and outfit recommendation app built on the **"Describe Once, Reuse Everywhere"** architecture.

## Architecture
- **Backend**: Python 3.13, Django 5.1, Django REST Framework, SimpleJWT (24h token), `drf-spectacular` (OpenAPI), Pillow, `imagehash`, `cryptography` (Fernet), Pydantic, `pytest`.
- **Frontend**: React (Vite), React Router, TanStack Query, Tailwind CSS, `lucide-react`.
- **Database**: SQLite by default (`db.sqlite3`), MySQL 8 via `DATABASE_URL`.
- **AI Layer**: Vision AI (`Gemini`, `Claude`, `OpenAI`, or `FakeProvider` for offline tests/demos) is called **once** per uploaded garment to generate a structured `ai_profile`. Search, filtering, recommendations, and wear-history insights run 100% locally on database reads.

## Quick Start

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp ..\.env.example .env
python manage.py migrate
python manage.py runserver
```

OpenAPI documentation is available at:
- `/api/schema/` (OpenAPI 3.0 YAML/JSON)
- `/api/docs/` (Swagger UI)

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Automated Tests & Coverage
```bash
cd backend
pytest --cov=accounts --cov=ai --cov=wardrobe --cov=recommendations --cov=history
```
