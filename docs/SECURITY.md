# Security Notes

## Secret handling

- Keep `NVIDIA_API_KEY` server-side only.
- Never commit `.env`, API keys, NGC registry passwords, screenshots containing credentials, or generated Chroma data.
- Do not create `NEXT_PUBLIC_NVIDIA_API_KEY`; every `NEXT_PUBLIC_*` variable is visible to browsers.
- Rotate NVIDIA/NGC credentials if they have been pasted into chats, issue trackers, logs, or pull requests.

## API protections

The FastAPI app enables configurable CORS and applies per-client rate limiting to `/chat`. Production deployments should additionally use provider-level DDoS protection, request logging, HTTPS, and secret scanning.
