from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional

MAX_RECIPIENTS = 50


class SendEmailRequest(BaseModel):
    """Send a ready-made email. The caller builds the content, the API only sends it."""

    api_key: str
    to: List[EmailStr] = Field(min_length=1, max_length=MAX_RECIPIENTS)
    subject: str = Field(min_length=1, max_length=200)
    html: str = Field(min_length=1)
    text: Optional[str] = None  # plain-text fallback for clients that do not show HTML

    @field_validator("subject")
    @classmethod
    def subject_single_line(cls, value: str) -> str:
        # Newlines in a header could be used to inject extra headers
        if "\n" in value or "\r" in value:
            raise ValueError("subject must be a single line")
        return value

    @field_validator("to")
    @classmethod
    def unique_recipients(cls, value: List[str]) -> List[str]:
        seen = set()
        unique = []
        for address in value:
            key = address.lower()
            if key not in seen:
                seen.add(key)
                unique.append(address)
        return unique


class SendEmailResponse(BaseModel):
    success: bool
    message: str
    emails_sent: int
    failed_recipients: List[str]
