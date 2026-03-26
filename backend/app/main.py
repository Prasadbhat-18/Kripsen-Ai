from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.modules.ai_insight import generate_ai_like_insights
from app.modules.detection_layer import run_hybrid_detection
from app.modules.input_validation import validate_and_preprocess
from app.modules.log_analysis import analyze_log_anomalies
from app.modules.parsing_engine import parse_content
from app.modules.policy_handler import apply_policy
from app.modules.risk_evaluator import evaluate_risk
from app.schemas.analyze import AnalyzeRequest, AnalyzeResponse, DetectedItem, PolicyDecision

try:
    from slowapi import Limiter
    from slowapi import _rate_limit_exceeded_handler
    from slowapi.errors import RateLimitExceeded
    from slowapi.middleware import SlowAPIMiddleware
    from slowapi.util import get_remote_address
except Exception:  # pragma: no cover
    Limiter = None
    _rate_limit_exceeded_handler = None
    RateLimitExceeded = None
    SlowAPIMiddleware = None
    get_remote_address = None


settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

limiter = None
if settings.enable_rate_limit and Limiter and get_remote_address and SlowAPIMiddleware:
    limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit_default])
    app.state.limiter = limiter
    app.add_middleware(SlowAPIMiddleware)
    if RateLimitExceeded and _rate_limit_exceeded_handler:
        app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.get("/")
def health() -> dict:
    return {"status": "ok", "service": settings.app_name}


def _perform_analysis(payload: AnalyzeRequest) -> AnalyzeResponse:
    processed_content = validate_and_preprocess(payload.input_type, payload.content)
    parsed = parse_content(processed_content)

    detections = run_hybrid_detection(parsed["lines"])
    anomalies = analyze_log_anomalies(parsed["lines"], log_focus=payload.options.log_focus)
    combined = detections + anomalies

    risk_score, severity, distribution = evaluate_risk(
        combined,
        strict_mode=payload.options.strict_mode,
    )

    overview, insights, recommended_action = generate_ai_like_insights(
        input_type=payload.input_type,
        detected_items=combined,
        risk_score=risk_score,
        severity=severity,
        distribution=distribution,
    )

    policy = apply_policy(
        original_content=processed_content,
        detected_items=combined,
        risk_score=risk_score,
        severity=severity,
        masking_enabled=payload.options.masking,
    )

    response_items = [
        DetectedItem(
            category=item["category"],
            match=item["match"],
            severity=item["severity"],
            line=item.get("line"),
            confidence=float(item.get("confidence", 0.9)),
            details=item.get("details"),
        )
        for item in combined
    ]

    return AnalyzeResponse(
        overview=overview,
        detected_items=response_items,
        risk_score=risk_score,
        severity=severity,
        recommended_action=recommended_action,
        insights=insights,
        policy=PolicyDecision(**policy),
    )


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
    return _perform_analysis(payload)
