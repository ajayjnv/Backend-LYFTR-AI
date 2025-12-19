from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
import re

PHONE_REGEX = re.compile(r"^\+\d+$")

class WebhookPayload(BaseModel):
    message_id: str = Field(..., min_length=1)
    from_: str = Field(..., alias="from")
    to: str
    ts: str
    text: Optional[str] = Field(default=None, max_length=4096)

    @field_validator("from_", "to")
    @classmethod
    def validate_phone(cls, v: str):
        if not PHONE_REGEX.match(v):
            raise ValueError("must be in +<digits> format")
        return v

    @field_validator("ts")
    @classmethod
    def validate_ts(cls, v: str):
        try:
            if not v.endswith("Z"):
                raise ValueError
            datetime.fromisoformat(v.replace("Z", "+00:00"))
            return v
        except Exception:
            raise ValueError("invalid ISO-8601 UTC timestamp")

    class Config:
        populate_by_name = True
