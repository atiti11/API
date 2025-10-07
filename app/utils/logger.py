# app/utils/logger.py - Vercel Compatible Version
import logging
import sys
import os
from datetime import datetime

# Detect if running on Vercel
IS_VERCEL = os.getenv("VERCEL") == "1"

# Define log format
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Create formatter
formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)

# Create logger
logger = logging.getLogger("email_api")
logger.setLevel(logging.INFO)

# Remove existing handlers to avoid duplicates
logger.handlers.clear()

if IS_VERCEL:
    # ==============================================================
    # VERCEL CONFIGURATION - Console only
    # ==============================================================
    # On Vercel, only use console output (captured by Vercel logs)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logger.info("🚀 Logger initialized for Vercel (console-only mode)")

else:
    # ==============================================================
    # LOCAL DEVELOPMENT CONFIGURATION - Console + Files
    # ==============================================================
    from pathlib import Path
    from logging.handlers import RotatingFileHandler

    # Create logs directory if it doesn't exist
    LOGS_DIR = Path("logs")
    LOGS_DIR.mkdir(exist_ok=True)

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File Handler with rotation
    file_handler = RotatingFileHandler(
        filename=LOGS_DIR / "app.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Error File Handler
    error_handler = RotatingFileHandler(
        filename=LOGS_DIR / "errors.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    logger.addHandler(error_handler)

    logger.info("🖥️  Logger initialized for local development (console + file mode)")

# Prevent log messages from being duplicated in parent loggers
logger.propagate = False


# Helper functions for structured logging
def log_api_request(endpoint: str, api_key: str, status: str):
    """Log API request with structured information"""
    logger.info(
        f"API Request - Endpoint: {endpoint} | API Key: {api_key[:8]}... | Status: {status}"
    )


def log_email_sent(to_email: str, subject: str, success: bool):
    """Log email sending attempt"""
    status = "SUCCESS" if success else "FAILED"
    logger.info(f"Email {status} - To: {to_email} | Subject: {subject}")


def log_customer_action(action: str, customer_email: str, details: str = ""):
    """Log customer-related actions"""
    logger.info(f"Customer {action} - Email: {customer_email} | {details}")


def log_error(context: str, error: Exception):
    """Log error with context"""
    logger.error(f"{context} - Error: {str(error)}", exc_info=True)


def log_warning(message: str, context: dict | None = None):
    """Log warning with optional context"""
    if context:
        context_str = " | ".join([f"{k}: {v}" for k, v in context.items()])
        logger.warning(f"{message} | Context: {context_str}")
    else:
        logger.warning(message)


# Example usage and testing
if __name__ == "__main__":
    # Test all log levels
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")

    # Test helper functions
    log_api_request("/v1/send-form", "abc123xyz", "success")
    log_email_sent("test@example.com", "Test Subject", True)
    log_customer_action("created", "customer@example.com", "New customer from form")
    log_warning("No collaborators found", {"api_key": "test123"})

    try:
        raise ValueError("Test error")
    except Exception as e:
        log_error("Testing error logging", e)

    if not IS_VERCEL:
        print(f"\n✅ Logs written to:")
        print(f"   - logs/app.log")
        print(f"   - logs/errors.log")
    else:
        print(f"\n✅ Logs sent to Vercel console (check Vercel dashboard)")
