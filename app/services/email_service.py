import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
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


async def send_html_email(
    to_email: str,
    subject: str,
    html_content: str,
    text_content: Optional[str] = None,
) -> bool:
    """Send HTML email (with optional plain-text fallback) using SMTP"""
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = settings.SMTP_USERNAME
        msg["To"] = to_email
        msg["Subject"] = subject

        # Plain text goes first, so clients that can show HTML prefer the HTML part
        if text_content:
            msg.attach(MIMEText(text_content, "plain", "utf-8"))

        # Attach HTML content
        html_part = MIMEText(html_content, "html", "utf-8")
        msg.attach(html_part)

        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)

        logger.info(f"Email sent successfully to {to_email}")
        return True

    except Exception as e:
        logger.error(f"Error sending email to {to_email}: {str(e)}")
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
