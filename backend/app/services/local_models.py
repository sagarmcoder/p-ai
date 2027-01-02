import httpx

from ..config import settings


def embed(texts: list[str]) -> list[list[float]]:
    response = httpx.post(
        f"{settings.OLLAMA_URL}/api/embed",
        json={"model": settings.LOCAL_EMBED_MODEL, "input": texts},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["embeddings"]


def chat(prompt: str) -> str:
    response = httpx.post(
        f"{settings.OLLAMA_URL}/api/chat",
        json={
            "model": settings.LOCAL_CHAT_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": settings.LOCAL_TEMPERATURE, "seed": 0},
        },
        timeout=300,
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()
