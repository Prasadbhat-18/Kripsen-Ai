from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def _base_payload(content: str, input_type: str = "log") -> dict:
    return {
        "input_type": input_type,
        "content": content,
        "options": {
            "masking": True,
            "strict_mode": True,
            "log_focus": True,
        },
    }


def test_analyze_suspicious_log_has_expected_security_findings() -> None:
    sample_log_path = Path(__file__).resolve().parents[2] / "samples" / "logs" / "suspicious-auth.log"
    content = sample_log_path.read_text(encoding="utf-8")

    response = client.post("/analyze", json=_base_payload(content, input_type="log"))

    assert response.status_code == 200
    body = response.json()

    categories = {item["category"] for item in body["detected_items"]}
    assert "password" in categories
    assert "stack_trace" in categories
    assert "debug_exposure" in categories
    assert "repeated_failures" in categories

    # token can be detected by either generic token rule or hardcoded secret rule
    assert "api_key_or_token" in categories or "hardcoded_secret" in categories

    assert body["risk_score"] >= 60
    assert body["severity"] in {"High", "Critical"}


def test_analyze_sql_injection_signature_is_detected() -> None:
    content = "SELECT * FROM users WHERE name = 'admin' OR 1=1 --"
    response = client.post("/analyze", json=_base_payload(content, input_type="sql"))

    assert response.status_code == 200
    body = response.json()

    categories = {item["category"] for item in body["detected_items"]}
    assert "sql_injection_hint" in categories
    assert body["risk_score"] >= 30


def test_masking_policy_turns_on_for_sensitive_content() -> None:
    content = "user=analyst email=security.team@example.com password=S3cretPass!"
    response = client.post("/analyze", json=_base_payload(content, input_type="text"))

    assert response.status_code == 200
    body = response.json()

    assert body["policy"]["masked"] is True
    assert body["policy"]["blocked"] is True


def test_blank_content_is_rejected() -> None:
    payload = _base_payload("   ", input_type="chat")
    response = client.post("/analyze", json=payload)

    assert response.status_code == 422
