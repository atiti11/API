from fastapi import APIRouter, HTTPException, status
from app.schemas.communication import SendEmailRequest, SendEmailResponse
from app.db.crud import get_api_key_by_key, create_sent_email
from app.services.email_service import send_html_email, send_admin_warning
from app.utils.logger import logger

router = APIRouter()


@router.post("/send-email", response_model=SendEmailResponse)
async def send_email(email_data: SendEmailRequest):
    """
    Send an email whose content is built by the caller:
    - Validate API key
    - Send the email to each recipient separately (recipients do not see each other)
    - Log every attempt
    - Warn the admin if any recipient failed
    """

    # Step 1: Validate API key
    api_key_obj = await get_api_key_by_key(email_data.api_key)
    if not api_key_obj or not api_key_obj.is_active:
        logger.warning("Tried using an invalid or inactive API key on /send-email")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API key"
        )

    # Step 2: Send to each recipient
    emails_sent_count = 0
    failed_recipients = []

    for recipient in email_data.to:
        success = await send_html_email(
            to_email=recipient,
            subject=email_data.subject,
            html_content=email_data.html,
            text_content=email_data.text,
        )

        if success:
            emails_sent_count += 1
        else:
            failed_recipients.append(recipient)

        # Step 3: Log the attempt (no customer or collaborator for direct emails)
        await create_sent_email(
            api_key=api_key_obj,
            collaborator=None,
            subject=email_data.subject,
            message=f"[to: {recipient}] {email_data.text or email_data.html}",
            success=success,
        )

    # Step 4: Warn admin about failures
    if failed_recipients:
        await send_admin_warning(
            error_message=f"Failed to send emails to {len(failed_recipients)} recipient(s)",
            context={
                "api_key_name": api_key_obj.name,
                "subject": email_data.subject,
                "failed_recipients": ", ".join(failed_recipients),
                "successful_sends": emails_sent_count,
            },
        )

    # Step 5: Return response
    if emails_sent_count == 0:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to send the email to any recipient",
        )

    return SendEmailResponse(
        success=not failed_recipients,
        message=f"Email sent to {emails_sent_count} of {len(email_data.to)} recipient(s).",
        emails_sent=emails_sent_count,
        failed_recipients=failed_recipients,
    )
