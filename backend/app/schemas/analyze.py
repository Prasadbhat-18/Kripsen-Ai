from typing import Literal

from pydantic import BaseModel, Field, field_validator


InputType = Literal["text", "file", "log", "sql", "chat"]
SeverityType = Literal["Low", "Medium", "High", "Critical"]


class AnalyzeOptions(BaseModel):
    masking: bool = True
    strict_mode: bool = True
    log_focus: bool = False


class AnalyzeRequest(BaseModel):
    input_type: InputType
    content: str = Field(..., min_length=1)
    options: AnalyzeOptions = Field(default_factory=AnalyzeOptions)

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("content must not be empty or whitespace only")
        return value


class DetectedItem(BaseModel):
    category: str
    match: str
    severity: SeverityType
    line: int | None = None
    confidence: float = Field(default=0.9, ge=0.0, le=1.0)
    details: str | None = None


class PolicyDecision(BaseModel):
    masked: bool
    blocked: bool
    reason: str


class AnalyzeResponse(BaseModel):
    overview: str
    detected_items: list[DetectedItem]
    risk_score: int = Field(..., ge=0, le=100)
    severity: SeverityType
    recommended_action: str
    insights: list[str]
    policy: PolicyDecision
