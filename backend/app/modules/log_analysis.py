from collections import Counter
import re


_FAILED_LOGIN_PATTERN = re.compile(r"(failed|invalid)\s+(login|password|credentials|auth)", re.IGNORECASE)
_DEBUG_EXPOSURE_PATTERN = re.compile(r"\bdebug\s*=\s*true\b", re.IGNORECASE)
_IP_PATTERN = re.compile(r"\b(?:25[0-5]|2[0-4]\d|[01]?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|[01]?\d?\d)){3}\b")


def analyze_log_anomalies(lines: list[tuple[int, str]], log_focus: bool = False) -> list[dict]:
    anomalies: list[dict] = []

    failure_lines: list[int] = []
    ip_counter: Counter[str] = Counter()

    for line_no, line in lines:
        if _FAILED_LOGIN_PATTERN.search(line):
            failure_lines.append(line_no)

        if _DEBUG_EXPOSURE_PATTERN.search(line):
            anomalies.append(
                {
                    "category": "debug_exposure",
                    "match": "debug=true",
                    "raw_match": "debug=true",
                    "severity": "High",
                    "line": line_no,
                    "confidence": 0.93,
                    "details": "Debug mode enabled in logs can leak sensitive internals.",
                }
            )

        for ip in _IP_PATTERN.findall(line):
            ip_counter[ip] += 1

    failure_threshold = 3 if log_focus else 4
    if len(failure_lines) >= failure_threshold:
        anomalies.append(
            {
                "category": "repeated_failures",
                "match": f"{len(failure_lines)} failed auth events",
                "raw_match": f"{len(failure_lines)} failed auth events",
                "severity": "Medium",
                "line": failure_lines[0],
                "confidence": 0.9,
                "details": "Repeated authentication failures may indicate brute force activity.",
            }
        )

    ip_repeat_threshold = 3 if log_focus else 5
    for ip, count in ip_counter.items():
        if count >= ip_repeat_threshold:
            anomalies.append(
                {
                    "category": "same_ip_repeated",
                    "match": f"{ip} repeated {count} times",
                    "raw_match": ip,
                    "severity": "Medium",
                    "line": None,
                    "confidence": 0.87,
                    "details": "The same IP appears repeatedly across log events.",
                }
            )

    return anomalies
