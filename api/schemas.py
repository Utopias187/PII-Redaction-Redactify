# api/schemas.py

from typing import List, Literal, Optional
from pydantic import BaseModel


class SpanSchema(BaseModel):
    start: int
    end: int
    ent: str
    conf: float
    source: str
    replacement: Optional[str] = None


class RedactRequest(BaseModel):
    text: str
    # Add a policy here to offer it. The API must not open any path a caller sends.
    policy_name: Literal["configs/policy.yaml"] = "configs/policy.yaml"
    mode: str = "placeholder"  # or "mask"


class RedactResponse(BaseModel):
    redacted_text: str
    spans: List[SpanSchema]
