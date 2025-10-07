from fastapi import APIRouter, HTTPException, status
from app.schemas.form import FormSubmissionRequest, FormSubmissionResponse
from app.db.crud import (
    get_api_key_by_key,
    get_collaborators_by_api_key,
    get_customer_by_email,
    create_customer,
    update_customer,
    create_sent_email,
)
from app.services.email_service import (
    create_collaborator_email_html,
    create_customer_confirmation_email_html,
    send_html_email,
    send_admin_warning,
)
from app.utils.logger import logger

router = APIRouter()


@router.post("/send-form", response_model=FormSubmissionResponse)
async def send_form(form_data: FormSubmissionRequest):
    """
    Handle form submission:
    - Validate API key
    - Create/update customer
    - Send emails to all collaborators
    - Send confirmation to customer
    - Log everything
    """

    # Step 1: Validate API key
    api_key_obj = await get_api_key_by_key(form_data.api_key)
    if not api_key_obj:
        logger.warning(f"Tried using non-existing API key: {form_data.api_key}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API key"
        )

    if not api_key_obj.is_active:
        logger.warning(f"Tried using inactive API key: {form_data.api_key}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API key"
        )

    # Step 2: Get all collaborators for this API key
    collaborators = await get_collaborators_by_api_key(api_key_obj.id)

    if not collaborators:
        logger.warning(f"No collaborators found for API key: {api_key_obj.name}")
        await send_admin_warning(
            error_message="No collaborators assigned to API key",
            context={
                "api_key_name": api_key_obj.name,
                "api_key_id": str(api_key_obj.id),
            },
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No collaborators assigned to this API key",
        )

    # Step 3: Create or update customer
    existing_customer = await get_customer_by_email(form_data.customer_email)

    if existing_customer:
        # Update customer with new non-null values
        update_data = {}
        if form_data.customer_name is not None:
            update_data["name"] = form_data.customer_name
        if form_data.customer_phone is not None:
            update_data["phone"] = form_data.customer_phone
        if form_data.time_to_contact is not None:
            update_data["time_to_contact"] = form_data.time_to_contact

        if update_data:
            customer = await update_customer(existing_customer.id, **update_data)
        else:
            customer = existing_customer
    else:
        # Create new customer
        customer = await create_customer(
            email=form_data.customer_email,
            name=form_data.customer_name,
            phone=form_data.customer_phone,
            time_to_contact=form_data.time_to_contact,
        )

    # Step 4: Create email content for collaborators
    email_subject = form_data.email_subject or "Info from API"
    collaborator_email_html = create_collaborator_email_html(
        api_key_web=api_key_obj.web,
        customer_name=form_data.customer_name,
        customer_email=form_data.customer_email,
        customer_phone=form_data.customer_phone,
        time_to_contact=form_data.time_to_contact,
        message=form_data.message,
    )

    # Step 5: Send emails to all collaborators
    emails_sent_count = 0
    failed_collaborators = []

    for collaborator in collaborators:
        success = await send_html_email(
            to_email=collaborator.email,
            subject=email_subject,
            html_content=collaborator_email_html,
        )

        if success:
            emails_sent_count += 1

            # Log successful email in database
            await create_sent_email(
                api_key=api_key_obj,
                collaborator=collaborator,
                subject=email_subject,
                message=form_data.message,
                success=True,
                customer=customer,
            )
        else:
            failed_collaborators.append(collaborator.email)

            # Log failed email in database
            await create_sent_email(
                api_key=api_key_obj,
                collaborator=collaborator,
                subject=email_subject,
                message=form_data.message,
                success=False,
                customer=customer,
            )

    # Step 6: Send confirmation email to customer
    customer_confirmation_sent = False
    confirmation_html = create_customer_confirmation_email_html(form_data.customer_name)

    customer_confirmation_sent = await send_html_email(
        to_email=form_data.customer_email,
        subject="Thank you for contacting us",
        html_content=confirmation_html,
    )

    # Step 7: Send warning to admin if there were failures
    if failed_collaborators:
        await send_admin_warning(
            error_message=f"Failed to send emails to {len(failed_collaborators)} collaborator(s)",
            context={
                "api_key_name": api_key_obj.name,
                "failed_collaborators": ", ".join(failed_collaborators),
                "customer_email": form_data.customer_email,
                "total_collaborators": len(collaborators),
                "successful_sends": emails_sent_count,
            },
        )

    # Step 8: Return response
    if emails_sent_count == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send emails to any collaborators",
        )

    return FormSubmissionResponse(
        success=True,
        message=f"Form submitted successfully. Emails sent to {emails_sent_count} collaborator(s).",
        emails_sent=emails_sent_count,
        customer_confirmation_sent=customer_confirmation_sent,
    )
