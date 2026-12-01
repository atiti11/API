import asyncio
from typing import List, Optional

import httpx

from app.core.config import settings
from app.utils.logger import logger


def create_collaborator_email_html(
    api_key_web: str,
    customer_name: Optional[str],
    customer_email: str,
    customer_phone: Optional[str],
    time_to_contact: Optional[str],
    message: str,
) -> str:
    """Create HTML email for collaborators"""

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 8px;
            }}
            .header {{
                background-color: #4CAF50;
                color: white;
                padding: 15px;
                border-radius: 8px 8px 0 0;
                text-align: center;
            }}
            .content {{
                background-color: white;
                padding: 20px;
                margin-top: 10px;
                border-radius: 8px;
            }}
            .info-row {{
                padding: 10px 0;
                border-bottom: 1px solid #eee;
            }}
            .label {{
                font-weight: bold;
                color: #555;
            }}
            .value {{
                color: #333;
                margin-left: 10px;
            }}
            .message-box {{
                background-color: #f5f5f5;
                padding: 15px;
                border-left: 4px solid #4CAF50;
                margin: 15px 0;
            }}
            .footer {{
                margin-top: 20px;
                padding-top: 20px;
                border-top: 1px solid #ddd;
                color: #777;
                font-size: 14px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h2>New Form Submission</h2>
            </div>
            <div class="content">
                <p>Hi, a customer answered a form on page <strong>{api_key_web}</strong></p>
                
                <div class="info-section">
    """

    # Add customer name if provided
    if customer_name:
        html += f"""
                    <div class="info-row">
                        <span class="label">Customer Name:</span>
                        <span class="value">{customer_name}</span>
                    </div>
        """

    # Always add email
    html += f"""
                    <div class="info-row">
                        <span class="label">Customer Email:</span>
                        <span class="value">{customer_email}</span>
                    </div>
    """

    # Add phone if provided
    if customer_phone:
        html += f"""
                    <div class="info-row">
                        <span class="label">Customer Phone:</span>
                        <span class="value">{customer_phone}</span>
                    </div>
        """

    # Add time to contact if provided
    if time_to_contact:
        html += f"""
                    <div class="info-row">
                        <span class="label">Time to Contact:</span>
                        <span class="value">{time_to_contact}</span>
                    </div>
        """

    # Add message
    html += f"""
                </div>
                
                <div class="message-box">
                    <div class="label">Message:</div>
                    <p>{message}</p>
                </div>
                
                <div class="footer">
                    <p>Best Regards,<br>Automated Form System</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """

    return html


def create_customer_confirmation_email_html(customer_name: Optional[str]) -> str:
    """Create HTML confirmation email for customer"""

    greeting = f"Dear {customer_name}" if customer_name else "Dear Customer"

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 8px;
            }}
            .header {{
                background-color: #2196F3;
                color: white;
                padding: 15px;
                border-radius: 8px 8px 0 0;
                text-align: center;
            }}
            .content {{
                background-color: white;
                padding: 20px;
                margin-top: 10px;
                border-radius: 8px;
            }}
            .footer {{
                margin-top: 20px;
                padding-top: 20px;
                border-top: 1px solid #ddd;
                color: #777;
                font-size: 14px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h2>Thank You for Your Submission</h2>
            </div>
            <div class="content">
                <p>{greeting},</p>
                
                <p>Thank you for contacting us! We have received your message and will get back to you as soon as possible.</p>
                
                <p>Our team typically responds within 24-48 hours during business days.</p>
                
                <p>If your inquiry is urgent, please don't hesitate to contact us directly.</p>
                
                <div class="footer">
                    <p>Best Regards,<br>Our Team</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """

    return html


RESEND_API_URL = "https://api.resend.com/emails"
RESEND_MAX_ATTEMPTS = 3

# Tests replace this with an httpx.MockTransport; in production it stays None (real network)
_transport: Optional[httpx.AsyncBaseTransport] = None


async def send_html_email(
    to_email: str,
    subject: str,
    html_content: str,
    text_content: Optional[str] = None,
) -> bool:
    """Send HTML email (with optional plain-text fallback) through the Resend API"""
    payload = {
        "from": settings.EMAIL_FROM,
        "to": [to_email],
        "subject": subject,
        "html": html_content,
    }
    if text_content:
        payload["text"] = text_content

    headers = {"Authorization": f"Bearer {settings.RESEND_API_KEY}"}

    for attempt in range(1, RESEND_MAX_ATTEMPTS + 1):
        try:
            async with httpx.AsyncClient(timeout=15, transport=_transport) as client:
                response = await client.post(RESEND_API_URL, json=payload, headers=headers)
        except httpx.HTTPError as e:
            logger.error(f"Error sending email to {to_email}: {type(e).__name__}: {e}")
            return False

        # Resend allows only a few requests per second; wait and retry when limited
        if response.status_code == 429 and attempt < RESEND_MAX_ATTEMPTS:
            await asyncio.sleep(attempt)
            continue

        if response.is_success:
            email_id = response.json().get("id")
            logger.info(f"Email sent successfully to {to_email} (Resend id: {email_id})")
            return True

        logger.error(
            f"Error sending email to {to_email}: Resend returned "
            f"{response.status_code}: {response.text[:300]}"
        )
        return False

    return False


async def send_admin_warning(error_message: str, context: dict):
    """Send warning email to admin"""
    try:
        subject = "⚠️ Email Sending Error - Form Submission System"

        html = f"""
        <!DOCTYPE html>
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: #d32f2f;">Email Sending Error</h2>
            <p><strong>Error:</strong> {error_message}</p>
            <h3>Context:</h3>
            <ul>
        """

        for key, value in context.items():
            html += f"<li><strong>{key}:</strong> {value}</li>"

        html += """
            </ul>
            <p style="color: #777; font-size: 12px; margin-top: 20px;">
                This is an automated warning from the Form Submission System.
            </p>
        </body>
        </html>
        """

        await send_html_email(
            to_email=settings.ADMIN_EMAIL, subject=subject, html_content=html
        )
    except Exception as e:
        logger.error(f"Failed to send admin warning: {str(e)}")
