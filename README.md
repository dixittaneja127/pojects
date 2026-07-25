# HES AI Assistant

Production-ready full-stack AI chatbot for Happy English School. It answers using content retrieved from the official website only: https://www.hes.edu.in/.

## Stack

- Frontend: Next.js 15, TypeScript, Tailwind CSS v4, Framer Motion, React Markdown, Lucide React
- Backend: Python 3.12, FastAPI, Uvicorn
- AI: NVIDIA NIM chat completions API
- Vector DB: ChromaDB
- Crawler: Playwright-ready Python crawler with BeautifulSoup4 and robots.txt support
- Deployment: Vercel frontend and Render backend

## Architecture

```mermaid
flowchart LR
  User --> Frontend[Next.js UI]
  Frontend --> Backend[FastAPI API]
  Backend --> Search[Semantic + keyword ranking]
  Search --> Chroma[(ChromaDB)]
  Backend --> NIM[NVIDIA NIM]
  Scheduler --> Crawler[Website crawler]
  Crawler --> Site[Official HES website]
  Crawler --> Chroma
```

## Environment variables

Copy `.env.example` to `.env`.

| Variable | Purpose |
| --- | --- |
| `NVIDIA_API_KEY` | Server-only NVIDIA NIM API key. Store it only in backend/Render environment variables. |
| `NVIDIA_BASE_URL` | NIM OpenAI-compatible base URL |
| `NVIDIA_MODEL` | Chat model name |
| `CRAWL_INTERVAL` | Scheduler interval in minutes |
| `CHROMA_PATH` | Persistent Chroma path |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins |
| `NEXT_PUBLIC_API_URL` | Browser-visible backend URL for the frontend |

## Local development

```bash
cp .env.example .env
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
uvicorn backend.app.main:app --reload
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000.

## Index the website

Run once locally or from the admin dashboard:

```bash
python scripts/sync.py
```

For continuous crawling every `CRAWL_INTERVAL` minutes:

```bash
python -m scheduler.worker
```

## Docker

```bash
docker compose up --build
```

Frontend: http://localhost:3000. Backend: http://localhost:8000.

## API

- `GET /health` health probe
- `POST /chat` grounded answer with citations
- `POST /chat/stream` server-sent token stream
- `POST /sync` crawl and update ChromaDB
- `GET /stats` admin metrics
- `GET /history` in-memory conversation history
- `POST /feedback` stores thumbs up/down feedback

## Deployment

### Backend on Render

1. Create a Web Service from this repository.
2. Root directory: `backend`.
3. Build command: `pip install -r requirements.txt && playwright install --with-deps chromium`.
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
5. Add the environment variables from `.env.example`.
6. Add persistent disk storage for `CHROMA_PATH`.

### Frontend on Vercel

1. Import the repository.
2. Root directory: `frontend`.
3. Set `NEXT_PUBLIC_API_URL` to the Render backend URL.
4. Deploy.

Using the Vercel CLI from a machine that has npm registry access and a Vercel login/token:

```bash
npm install -g vercel
cd frontend
vercel link
vercel env add NEXT_PUBLIC_API_URL production
vercel --prod
```

## NVIDIA API key handling

The NVIDIA key must never be committed, pasted into frontend code, or exposed through `NEXT_PUBLIC_*` variables. If you received an NGC key or registry password, place only the API key value in the backend `.env` file as `NVIDIA_API_KEY`. The frontend talks to FastAPI; it never calls NVIDIA directly. Rotate the key immediately if it has been shared publicly.

## Safety and grounding

The prompt instructs NVIDIA NIM to answer only from retrieved official website chunks. If retrieval finds no relevant content, the API returns: `I couldn't find this information on the official Happy English School website.`

## Troubleshooting

- If every answer asks for `NVIDIA_API_KEY`, set it in the backend environment and restart.
- If search has no results, run `python scripts/sync.py` first.
- If crawling finds few pages, verify the school website and robots.txt availability.
- If CORS fails, add your frontend origin to `CORS_ORIGINS`.
