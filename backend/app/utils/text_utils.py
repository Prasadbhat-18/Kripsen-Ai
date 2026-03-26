import re


def sanitize_text(content: str) -> str:
    sanitized = content.replace("\x00", "")
    sanitized = re.sub(r"[\t\r]+", " ", sanitized)
    return sanitized.strip()


def iter_lines_with_numbers(content: str) -> list[tuple[int, str]]:
    return [(idx + 1, line) for idx, line in enumerate(content.splitlines())]


def truncate_for_display(text: str, limit: int = 160) -> str:
    if len(text) <= limit:
        return text
    return f"{text[: limit - 3]}..."
