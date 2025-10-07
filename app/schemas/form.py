from pydantic import BaseModel, EmailStr
from typing import Optional


class FormSubmissionRequest(BaseModel):
    api_key: str
    message: str
    email_subject: Optional[str] = None
    customer_email: EmailStr
    customer_phone: Optional[str] = None
    customer_name: Optional[str] = None
    time_to_contact: Optional[str] = None


class FormSubmissionResponse(BaseModel):
    success: bool
    message: str
    emails_sent: int
    customer_confirmation_sent: bool
