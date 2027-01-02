import httpx

from ..config import settings


def embed(texts: list[str], batch: int = 200) -> list[list[float]]:
    """Long notes can have hundreds of lines, so they go in batches."""
    return [v for i in range(0, len(texts), batch) for v in _embed(texts[i:i + batch])]


def _embed(texts: list[str]) -> list[list[float]]:
    response = httpx.post(
        f"{settings.OLLAMA_URL}/api/embed",
        json={"model": settings.LOCAL_EMBED_MODEL, "input": texts},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["embeddings"]


def chat(prompt: str, schema: dict | None = None) -> str:
    """Ask the chat model. With a schema, Ollama makes it reply in that JSON shape."""
    response = httpx.post(
        f"{settings.OLLAMA_URL}/api/chat",
        json={
            "model": settings.LOCAL_CHAT_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": settings.LOCAL_TEMPERATURE, "seed": 0,
                        "num_ctx": settings.LOCAL_CONTEXT},
            **({"format": schema} if schema else {}),
            **({} if settings.LOCAL_THINK is None else {"think": settings.LOCAL_THINK}),
        },
        timeout=300,
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()
