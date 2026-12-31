# OTAKU ARCHIVE // LOG_v1.0

Personal blog built with **Vue 3 + TypeScript + FastAPI + SQLite**, following the Indie Zine / Risograph / Neo-Brutalism design system in `design/PRINCIPLE.md` (**Expressive Shell, Restrained Reading**).

## Project Structure

- `.venv/` — Dedicated Python 3.12 virtual environment
- `scripts/portrait_to_ascii.py` — Step 1 edge-aware portrait-to-ASCII generator CLI
- `scripts/output/ascii-heroine.txt` — Generated ASCII portrait from `ascii-heroine.jpeg` (consumed by FastAPI & Vue Homepage Hero)
- `scripts/output/ascii-heroine-preview.png` — Visual cobalt-on-paper PNG preview of the generated ASCII portrait
- `scripts/generate_demo_figures.py` — Generates local archival figures under `backend/static/figures/`
- `backend/` — FastAPI REST API + SQLite database + RSS 2.0 feed (`/api/rss.xml`) + pytest suite
- `frontend/` — Vue 3 + TypeScript + Vite SPA strictly adhering to the 3-color Riso palette (`#F5F4EF` / `#162032` / `#0B4F9C` / `#D62839`)

## Step 1: Regenerate Portrait ASCII Art

```powershell
.\.venv\Scripts\python.exe scripts\portrait_to_ascii.py ascii-heroine.jpeg `
  -o scripts\output\ascii-heroine.txt `
  --preview scripts\output\ascii-heroine-preview.png
```

Optional tuning flags: `--cols 134 --aspect 0.52 --ramp bbs --gamma 1.08 --line-weight 0.42 --edge-weight 0.35`.

## Step 2: Run the Full-Stack Blog

### 1. Start FastAPI Backend (`http://127.0.0.1:8000`)

```powershell
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Start Vue 3 Frontend (`http://127.0.0.1:5173`)

```powershell
cd frontend
npm run dev
```

### 3. Run Verification Tests

```powershell
# Backend API tests
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m pytest backend\tests\test_api.py -v

# Frontend TypeScript check & production build
cd frontend
npm run build
```
