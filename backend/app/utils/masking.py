import re


def mask_value(value: str, keep_start: int = 2, keep_end: int = 2) -> str:
    if len(value) <= keep_start + keep_end:
        return "*" * len(value)
    middle = "*" * (len(value) - keep_start - keep_end)
    return f"{value[:keep_start]}{middle}{value[-keep_end:]}"


def mask_email(value: str) -> str:
    parts = value.split("@")
    if len(parts) != 2:
        return mask_value(value)
    local, domain = parts
    masked_local = mask_value(local, keep_start=1, keep_end=0)
    return f"{masked_local}@{domain}"


def apply_masking(content: str, replacements: list[tuple[str, str]]) -> str:
    masked_content = content
    for original, masked in replacements:
        if not original:
            continue
        masked_content = re.sub(re.escape(original), masked, masked_content)
    return masked_content
