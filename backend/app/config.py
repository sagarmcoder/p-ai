# env vars (pydantic Settings)
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    DB_URL: str
    S3_BUCKET: str
    AWS_REGION: str = "ca-central-1"
    BEDROCK_REGION: str | None = None
    BEDROCK_EMBED_MODEL: str = "amazon.titan-embed-text-v2:0"
    BEDROCK_CHAT_MODEL: str = "amazon.titan-text-express-v1" # default

    # new: allow AWS profile to be set via .env
    AWS_PROFILE: str | None = None
    # add these
    DRY_INGEST: bool = False
    USE_LOCAL: bool = False
    NOTES_DIR: str = "~/Documents/P_AI-notes"
    OLLAMA_URL: str = "http://localhost:11434"
    LOCAL_EMBED_MODEL: str = "bge-m3"
    LOCAL_CHAT_MODEL: str = "gemma3:4b"
    LOCAL_TEMPERATURE: float = 0.2
    # Set to false for a model that thinks out loud first, such as qwen3.5. Leave empty otherwise.
    LOCAL_THINK: bool | None = None
    # Longest piece of a chunk the chat model sees. 0 means the whole chunk.
    SNIPPET_MAX_CHARS: int = 700
    # How notes are cut: "today", "basic" (also at divider lines) or "full" (also bold titles,
    # headings as hints, and long topics at their gaps). Sync again after changing it.
    CHUNKING: str = "today"
    # Search every line, then give the model the piece that the line sits in. Sync again too.
    LINE_SEARCH: bool = False
    # Show the lines around each found piece: "none", "closest" (3 above and below) or "fading"
    # (also 1 line from two pieces away). Made for CHUNKING "full".
    LINKED_PIECES: str = "none"
    # How many pieces of the notes the chat model gets.
    TOP_K: int = 4
    # How much the local chat model can read at once, in tokens. Ollama silently cuts the rest.
    LOCAL_CONTEXT: int = 8192
    # Read notes by their layout: blank lines, titles, arrows, bold.
    NOTES_LEGEND: bool = False
    # With NOTES_LEGEND on, use the short, loose reading guide instead of the full one.
    SHORT_LEGEND: bool = False
    # Show the model a few solved examples first.
    ANSWER_EXAMPLES: bool = False
    # Work through five steps before answering.
    ANSWER_STEPS: bool = False
    # Check with code that an answer's facts are about who or what was asked.
    FACT_CHECK: bool = False
    # When something looks off, let the model look again and decide, instead of dropping its answer.
    SECOND_LOOK: bool = False
    # Let code do comparisons and totals. The model only finds the numbers.
    CODE_MATH: bool = False
    USE_PYMUPDF: bool = True
    EMBED_BATCH_SIZE: int = 64
    EMBED_TIMEOUT_SECS: int = 30

    # ✅ FIXED — use '=' not ':' and 'extra' not 'extras'
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

settings = Settings()


