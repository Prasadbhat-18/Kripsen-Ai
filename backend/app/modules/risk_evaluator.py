from collections import Counter


_SEVERITY_POINTS = {
    "Low": 8,
    "Medium": 18,
    "High": 32,
    "Critical": 45,
}

_CATEGORY_WEIGHTS = {
    "email": 1.0,
    "phone": 1.0,
    "ip_address": 1.1,
    "stack_trace": 1.2,
    "sql_injection_hint": 1.35,
    "api_key_or_token": 1.5,
    "hardcoded_secret": 1.55,
    "password": 1.75,
    "credential_pair": 1.8,
    "repeated_failures": 1.3,
    "same_ip_repeated": 1.25,
    "debug_exposure": 1.4,
}


def evaluate_risk(detected_items: list[dict], strict_mode: bool) -> tuple[int, str, dict]:
    if not detected_items:
        return 0, "Low", {"counts": {}, "strict_mode": strict_mode}

    raw_score = 0.0
    severity_counter: Counter[str] = Counter()
    category_counter: Counter[str] = Counter()

    for item in detected_items:
        severity = item.get("severity", "Low")
        category = item.get("category", "unknown")

        base = _SEVERITY_POINTS.get(severity, 8)
        weight = _CATEGORY_WEIGHTS.get(category, 1.0)
        confidence = float(item.get("confidence", 0.9))

        raw_score += base * weight * confidence
        severity_counter[severity] += 1
        category_counter[category] += 1

    if strict_mode:
        if severity_counter["Critical"] > 0:
            raw_score += 20
        elif severity_counter["High"] > 0:
            raw_score += 12
        elif severity_counter["Medium"] > 0:
            raw_score += 6

    score = max(0, min(int(round(raw_score)), 100))

    if score >= 85:
        severity = "Critical"
    elif score >= 60:
        severity = "High"
    elif score >= 30:
        severity = "Medium"
    else:
        severity = "Low"

    distribution = {
        "counts": dict(category_counter),
        "severity_counts": dict(severity_counter),
        "strict_mode": strict_mode,
    }

    return score, severity, distribution
