from __future__ import annotations

import httpx

from backend.app.config import settings

FALLBACK_ANSWER = "I couldn't find this information on the official Happy English School website."

SYSTEM_PROMPT = """You are HES AI Assistant for Happy English School.
Answer only from the provided official website context.
Do not use prior knowledge. Do not guess. If the context does not contain the answer,
return the configured fallback sentence exactly. Include concise, helpful Markdown.
"""


async def generate_grounded_answer(question: str, context: str) -> str:
    """Generate a response from NVIDIA NIM using only retrieved context."""
    if not context.strip():
        return FALLBACK_ANSWER

    if not settings.nvidia_api_key:
        return (
            f"{FALLBACK_ANSWER}\n\n"
            "The backend is running, but NVIDIA_API_KEY is not configured on the server."
        )

    user_prompt = (
        f"Fallback sentence: {FALLBACK_ANSWER}\n\n"
        f"Official website context:\n{context}\n\n"
        f"Question: {question}"
    )

    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{settings.nvidia_base_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {settings.nvidia_api_key}"},
            json={
                "model": settings.nvidia_model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.1,
                "top_p": 0.7,
            },
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()
