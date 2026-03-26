import re

from app.utils.text_utils import truncate_for_display


_RULES: list[dict] = [
    {
        "category": "email",
        "severity": "Low",
        "confidence": 0.95,
        "pattern": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "details": "Email address detected.",
    },
    {
        "category": "phone",
        "severity": "Low",
        "confidence": 0.9,
        "pattern": re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b"),
        "details": "Phone number pattern detected.",
    },
    {
        "category": "api_key_or_token",
        "severity": "High",
        "confidence": 0.92,
        "pattern": re.compile(r"\b(?:api[_-]?key|token|secret)\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}[\"']?", re.IGNORECASE),
        "details": "Potential API key or token exposure.",
    },
    {
        "category": "password",
        "severity": "Critical",
        "confidence": 0.98,
        "pattern": re.compile(r"\b(?:password|passwd|pwd)\s*[:=]\s*[\"']?[^\s\"']{4,}[\"']?", re.IGNORECASE),
        "details": "Password-like credential exposed.",
    },
    {
        "category": "stack_trace",
        "severity": "Medium",
        "confidence": 0.86,
        "pattern": re.compile(r"(?:Traceback \(most recent call last\)|\bat\s+[\w.$]+\([\w.]+:\d+\)|Exception in thread)", re.IGNORECASE),
        "details": "Stack trace fragment found.",
    },
    {
        "category": "ip_address",
        "severity": "Low",
        "confidence": 0.85,
        "pattern": re.compile(r"\b(?:25[0-5]|2[0-4]\d|[01]?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|[01]?\d?\d)){3}\b"),
        "details": "IP address detected.",
    },
    {
        "category": "sql_injection_hint",
        "severity": "High",
        "confidence": 0.88,
        "pattern": re.compile(r"(?:\bunion\b\s+\bselect\b|\bor\b\s+1=1|--\s*$|\bdrop\b\s+\btable\b)", re.IGNORECASE),
        "details": "Potential SQL injection signature.",
    },
    {
        "category": "hardcoded_secret",
        "severity": "High",
        "confidence": 0.94,
        "pattern": re.compile(r"\b(?:AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|sk_live_[A-Za-z0-9]{12,})\b"),
        "details": "Hardcoded secret pattern detected.",
    },
    {
        "category": "credential_pair",
        "severity": "Critical",
        "confidence": 0.95,
        "pattern": re.compile(r"\b(?:username|user)\s*[:=]\s*\S+\s+(?:password|pwd)\s*[:=]\s*\S+", re.IGNORECASE),
        "details": "Username and password pair found.",
    },
]


def run_hybrid_detection(lines: list[tuple[int, str]]) -> list[dict]:
    detections: list[dict] = []
    seen: set[tuple[str, str, int]] = set()

    for line_no, line in lines:
        for rule in _RULES:
            for match in rule["pattern"].finditer(line):
                raw_match = match.group(0)
                key = (rule["category"], raw_match, line_no)
                if key in seen:
                    continue
                seen.add(key)

                detections.append(
                    {
                        "category": rule["category"],
                        "match": truncate_for_display(raw_match),
                        "raw_match": raw_match,
                        "severity": rule["severity"],
                        "line": line_no,
                        "confidence": rule["confidence"],
                        "details": rule["details"],
                    }
                )

    return detections
