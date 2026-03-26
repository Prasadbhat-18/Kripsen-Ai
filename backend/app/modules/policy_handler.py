from app.utils.masking import apply_masking, mask_email, mask_value


def apply_policy(
    original_content: str,
    detected_items: list[dict],
    risk_score: int,
    severity: str,
    masking_enabled: bool,
) -> dict:
    replacements: list[tuple[str, str]] = []

    if masking_enabled:
        for item in detected_items:
            raw = item.get("raw_match", "")
            if not raw:
                continue

            category = item.get("category", "")
            if category == "email":
                masked = mask_email(raw)
            elif category in {"ip_address", "phone"}:
                masked = mask_value(raw, keep_start=0, keep_end=2)
            else:
                masked = mask_value(raw)
            replacements.append((raw, masked))

    _ = apply_masking(original_content, replacements) if replacements else original_content

    blocked = severity == "Critical" or risk_score >= 80
    flagged = severity in {"High", "Critical"} or risk_score >= 60

    if blocked:
        reason = "High-confidence critical exposure detected. Content should be blocked."
    elif flagged:
        reason = "Sensitive indicators found. Content should be flagged for review."
    else:
        reason = "No blocking policy triggered. Monitor and retain logs for audit."

    return {
        "masked": bool(masking_enabled and len(replacements) > 0),
        "blocked": blocked,
        "reason": reason,
    }
