from fastapi import HTTPException

from app.config import get_settings
from app.utils.text_utils import sanitize_text


_ALLOWED_INPUT_TYPES = {"text", "file", "log", "sql", "chat"}


def validate_and_preprocess(input_type: str, content: str) -> str:
    settings = get_settings()

    if input_type not in _ALLOWED_INPUT_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported input_type")

    if not isinstance(content, str):
        raise HTTPException(status_code=400, detail="content must be a string")

    processed = sanitize_text(content)
    if not processed:
        raise HTTPException(status_code=400, detail="content cannot be empty")

    if len(processed) > settings.max_content_length:
        raise HTTPException(
            status_code=413,
            detail=f"content exceeds max length ({settings.max_content_length})",
        )

    return processed
