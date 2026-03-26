from collections import Counter


def generate_ai_like_insights(
    input_type: str,
    detected_items: list[dict],
    risk_score: int,
    severity: str,
    distribution: dict,
) -> tuple[str, list[str], str]:
    if not detected_items:
        overview = "No notable sensitive patterns were detected in the submitted content."
        insights = [
            "The content appears low risk based on deterministic pattern analysis.",
            "Continue monitoring for drift in data quality and policy violations.",
        ]
        return overview, insights, "Proceed with normal handling and routine monitoring."

    category_counter = Counter(item.get("category", "unknown") for item in detected_items)
    top_categories = category_counter.most_common(3)
    top_category_text = ", ".join(f"{cat} ({count})" for cat, count in top_categories)

    overview = (
        f"Analysis for {input_type} input found {len(detected_items)} notable signals. "
        f"Top indicators: {top_category_text}."
    )

    insights: list[str] = []

    if category_counter.get("password", 0) or category_counter.get("credential_pair", 0):
        insights.append("Credential exposure was detected; rotate affected credentials immediately.")

    if category_counter.get("api_key_or_token", 0) or category_counter.get("hardcoded_secret", 0):
        insights.append("Secret-like tokens were identified; revoke and reissue keys with tighter scoping.")

    if category_counter.get("sql_injection_hint", 0):
        insights.append("Input includes SQL injection signatures; enforce parameterized queries and WAF rules.")

    if category_counter.get("repeated_failures", 0) or category_counter.get("same_ip_repeated", 0):
        insights.append("Authentication anomaly pattern suggests possible brute-force or scripted probing.")

    if category_counter.get("debug_exposure", 0) or category_counter.get("stack_trace", 0):
        insights.append("Operational debug details are present and may leak internal architecture context.")

    severity_counts = distribution.get("severity_counts", {})
    insights.append(
        f"Risk distribution by severity: Low={severity_counts.get('Low', 0)}, "
        f"Medium={severity_counts.get('Medium', 0)}, High={severity_counts.get('High', 0)}, "
        f"Critical={severity_counts.get('Critical', 0)}."
    )

    if severity == "Critical" or risk_score >= 85:
        action = "Block transmission, quarantine payload, and trigger incident response workflow."
    elif severity == "High" or risk_score >= 60:
        action = "Flag for security review, mask sensitive fields, and require manual approval."
    elif severity == "Medium" or risk_score >= 30:
        action = "Allow with caution, apply masking, and schedule targeted remediation."
    else:
        action = "Allow processing with standard safeguards and periodic audit."

    return overview, insights, action
