from typing import Optional, List
from uuid import UUID
from datetime import datetime, timedelta
from app.db.models import SentEmail, APIKey, Customer, Collaborator


async def create_sent_email(
    api_key_id: UUID,
    collaborator_id: UUID,
    subject: str,
    message: str,
    success: bool,
    customer_id: Optional[UUID] = None,
) -> SentEmail:
    """Create a new sent email record"""
    sent_email = SentEmail(
        api_key_id=api_key_id,
        customer_id=customer_id,
        collaborator_id=collaborator_id,
        subject=subject,
        message=message,
        success=success,
    )
    await sent_email.save()
    return sent_email


async def get_sent_email_by_id(email_id: UUID) -> Optional[SentEmail]:
    """Get sent email by ID"""
    return await SentEmail.objects().where(SentEmail.id == email_id).first()


async def get_all_sent_emails(skip: int = 0, limit: int = 100) -> List[SentEmail]:
    """Get all sent emails with pagination"""
    return (
        await SentEmail.objects()
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )


async def get_sent_emails_by_api_key(
    api_key_id: UUID, skip: int = 0, limit: int = 100
) -> List[SentEmail]:
    """Get all emails sent by a specific API key"""
    return (
        await SentEmail.objects()
        .where(SentEmail.api_key == api_key_id)
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )


async def get_sent_emails_by_customer(
    customer_id: UUID, skip: int = 0, limit: int = 100
) -> List[SentEmail]:
    """Get all emails sent about a specific customer"""
    return (
        await SentEmail.objects()
        .where(SentEmail.customer == customer_id)
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )


async def get_sent_emails_by_collaborator(
    collaborator_id: UUID, skip: int = 0, limit: int = 100
) -> List[SentEmail]:
    """Get all emails sent to a specific collaborator"""
    return (
        await SentEmail.objects()
        .where(SentEmail.collaborator == collaborator_id)
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )


async def get_sent_emails_by_date_range(
    start_date: datetime, end_date: datetime, skip: int = 0, limit: int = 100
) -> List[SentEmail]:
    """Get emails sent within a date range"""
    return (
        await SentEmail.objects()
        .where((SentEmail.sent_at >= start_date) & (SentEmail.sent_at <= end_date))
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )


async def get_recent_sent_emails(
    days: int = 7, skip: int = 0, limit: int = 100
) -> List[SentEmail]:
    """Get emails sent in the last N days"""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    return (
        await SentEmail.objects()
        .where(SentEmail.sent_at >= cutoff_date)
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )


async def get_successful_emails(skip: int = 0, limit: int = 100) -> List[SentEmail]:
    """Get all successfully sent emails"""
    return (
        await SentEmail.objects()
        .where(SentEmail.success == True)
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )


async def get_failed_emails(skip: int = 0, limit: int = 100) -> List[SentEmail]:
    """Get all failed emails"""
    return (
        await SentEmail.objects()
        .where(SentEmail.success == False)
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )


async def count_sent_emails() -> int:
    """Count total sent emails"""
    return await SentEmail.count()


async def count_successful_emails() -> int:
    """Count successful emails"""
    return await SentEmail.count().where(SentEmail.success == True)


async def count_failed_emails() -> int:
    """Count failed emails"""
    return await SentEmail.count().where(SentEmail.success == False)


async def count_emails_by_api_key(api_key_id: UUID) -> int:
    """Count emails sent by a specific API key"""
    return await SentEmail.count().where(SentEmail.api_key == api_key_id)


async def delete_sent_email(email_id: UUID) -> bool:
    """Delete sent email record (rarely needed)"""
    result = await SentEmail.delete().where(SentEmail.id == email_id)
    return result > 0


async def get_sent_emails_with_relations(skip: int = 0, limit: int = 10) -> List[dict]:
    """
    Get sent emails with related customer and collaborator data
    Returns a list of dicts with expanded information
    """
    emails = (
        await SentEmail.select()
        .offset(skip)
        .limit(limit)
        .order_by(SentEmail.sent_at, ascending=False)
    )

    result = []
    for email in emails:
        email_dict = {
            "id": str(email["id"]),
            "subject": email["subject"],
            "message": email["message"],
            "success": email["success"],
            "sent_at": email["sent_at"],
        }

        # Get related customer if exists
        if email["customer_id"]:
            customer = (
                await Customer.objects()
                .where(Customer.id == email["customer_id"])
                .first()
            )
            email_dict["customer"] = (
                {"id": str(customer.id), "name": customer.name, "email": customer.email}
                if customer
                else None
            )

        # Get related collaborator
        if email["collaborator_id"]:
            collaborator = (
                await Collaborator.objects()
                .where(Collaborator.id == email["collaborator_id"])
                .first()
            )
            email_dict["collaborator"] = (
                {
                    "id": str(collaborator.id),
                    "name": collaborator.name,
                    "email": collaborator.email,
                }
                if collaborator
                else None
            )

        result.append(email_dict)

    return result
