# Architecture

```mermaid
flowchart LR
  User --> Next[Next.js 15 UI]
  Next --> API[FastAPI]
  API --> RAG[Hybrid RAG]
  RAG --> Chroma[(ChromaDB)]
  API --> NIM[NVIDIA NIM]
  Scheduler --> Crawler[Playwright/BeautifulSoup crawler]
  Crawler --> HES[hes.edu.in]
  Crawler --> Chroma
```

The backend crawls only `https://www.hes.edu.in/`, stores page hashes, updates changed embeddings, retrieves ranked chunks, and instructs the model to answer only from retrieved context.
