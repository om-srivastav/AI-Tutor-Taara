# AI Tutor — Full Stack (Frontend + Backend + Gemini Chatbot)

Complete project: FastAPI backend + plain HTML/CSS/JS frontend, with the
Gemini-powered `/api/chat` tutor chatbot already wired into both sides.

```
ai-tutor-fullstack/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── render.yaml
│   └── app/
│       ├── config.py          (modified: +GEMINI_API_KEY)
│       ├── database.py
│       ├── models.py
│       ├── schemas.py         (modified: +ChatRequest/ChatResponse)
│       ├── security.py
│       ├── youtube_service.py
│       ├── services/
│       │   └── gemini_service.py   (new)
│       └── routers/
│           ├── auth.py
│           ├── mentors.py
│           ├── doubts.py
│           ├── youtube.py
│           ├── resources.py
│           └── chatbot.py          (new — POST /api/chat)
└── frontend/
    ├── index.html
    ├── home.html
    ├── login.html
    ├── student.html            (modified: Gemini chat widget)
    ├── teacher.html
    ├── dashboard.html
    ├── progress.html
    ├── quiz.html
    ├── vercel.json
    ├── css/
    │   └── style.css           ⚠️ PLACEHOLDER — see below
    └── js/
        ├── app.js
        └── quiz-data.js
```

## `frontend/css/style.css` is now a complete stylesheet

Every class and ID referenced across all 8 HTML pages is styled: navbar,
buttons, cards, glassmorphism, subject tiles, login/auth, dashboard chat,
student AI chat widget, quiz interface, progress bars/badges, teacher
tabs, footer, confetti, custom scrollbar. Dark mode works automatically
via `prefers-color-scheme` (no toggle button exists yet — see below).

**Two things are intentionally NOT wired up, because they need JS, not
CSS, and this pass only touched `style.css`:**

- **Dark/light mode toggle button** — dark mode currently follows the
  OS setting only. `[data-theme="dark"]` / `[data-theme="light"]`
  attribute hooks exist on `<html>` if you want to add a manual toggle
  later — a few lines of JS to flip the attribute and save it to
  localStorage is all that's needed.
- **Toast notifications** — `.toast` / `.toast.show` / `#toast-container`
  are fully styled and ready, but nothing in the JS currently creates
  or shows a toast element. Same for `.loader` / `.loader-overlay`.

Ask separately if you want either of those wired into `app.js`.

## What was actually changed vs. your original files

**Backend — modified (small, additive changes only):**
- `app/config.py` — one new field: `GEMINI_API_KEY: str = ""`
- `app/schemas.py` — appended `ChatRequest` / `ChatResponse` at the end
- `main.py` — added `chatbot` to the router import line and one
  `app.include_router(chatbot.router)` line

**Backend — new:**
- `app/services/gemini_service.py`
- `app/routers/chatbot.py`
- `app/__init__.py`, `app/routers/__init__.py`, `app/services/__init__.py`
  (empty package markers — required for `from app...` imports to resolve
  when this is unzipped fresh; your original zip likely had these too,
  they just weren't part of what was uploaded to me)

**Backend — untouched:** `database.py`, `models.py`, `security.py`,
`youtube_service.py`, `auth.py`, `mentors.py`, `doubts.py`, `youtube.py`,
`resources.py` — byte-for-byte identical to what you uploaded.

**Frontend — modified:**
- `student.html` — the "Ask the AI Tutor" placeholder box replaced with
  a full chat widget (bubbles, typing indicator, auto-scroll, Enter-to-send)
  wired to `POST /api/chat`

**Frontend — untouched:** every other HTML file, `app.js`, `quiz-data.js`.

## Before you deploy

1. **Drop in your real `css/style.css`** (see above — this is the only
   hard blocker).
2. **Set `GEMINI_API_KEY` in `backend/.env`** (copy from `.env.example`
   first) — get a key from Google AI Studio.
3. **Edit `frontend/student.html`'s `API_BASE_URL` constant** from
   `http://127.0.0.1:8000` to your live Render backend URL once deployed.
   Local testing works as-is; deployed frontend will silently fail to
   reach a deployed backend until this is changed.
4. **SQLite on Render's free tier is ephemeral** — every redeploy wipes
   your database (users, doubts, mentors, everything). Fine for a demo,
   not fine for production. Move to Postgres or add a persistent disk
   before real users touch this.

## Run locally

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env      # fill in JWT_SECRET, YOUTUBE_API_KEY, GEMINI_API_KEY
uvicorn main:app --reload
# backend now at http://127.0.0.1:8000 — check /docs
```

Then open `frontend/index.html` directly in a browser (or use VS Code's
Live Server, per the original project's README) — `API_BASE_URL` already
points at `127.0.0.1:8000` so the chat widget works out of the box locally.

## Deploy

- **Backend → Render**: point Render at `backend/` as the root, it'll pick
  up `render.yaml`. Set `JWT_SECRET`, `YOUTUBE_API_KEY`, `GEMINI_API_KEY`
  manually in the Render dashboard env panel (not committed to git).
- **Frontend → Vercel**: point Vercel at `frontend/` as the root, it'll
  pick up `vercel.json`. Remember to update `API_BASE_URL` in
  `student.html` first (step 3 above) and redeploy after.
