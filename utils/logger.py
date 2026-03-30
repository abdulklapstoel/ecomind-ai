"""
Logging utilities for EcoMind AI
"""
import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path


def setup_logging(name: str = "ecomind_ai", level: int = logging.INFO) -> logging.Logger:
    """
    Set up logging for the application.

    Args:
        name: Logger name
        level: Logging level

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Don't configure if already configured
    if logger.handlers:
        return logger

    logger.setLevel(level)

    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # Formatters
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    console_formatter = logging.Formatter(
        '%(levelname)s - %(message)s'
    )

    # File handler with rotation
    log_file = logs_dir / "ecomind.log"
    file_handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=10*1024*1024, backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)

    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def log_user_action(logger: logging.Logger, action: str, user_id: str = "guest",
                   details: dict = None, level: str = "info"):
    """
    Log user actions for analytics and debugging.

    Args:
        logger: Logger instance
        action: Action performed (e.g., "chat_message", "impact_analysis")
        user_id: User identifier
        details: Additional details about the action
        level: Log level ("debug", "info", "warning", "error")
    """
    message = f"User {user_id} performed action: {action}"
    if details:
        message += f" - Details: {details}"

    log_method = getattr(logger, level.lower(), logger.info)
    log_method(message)


def log_error(logger: logging.Logger, error: Exception, context: str = "",
             user_id: str = "guest"):
    """
    Log errors with context.

    Args:
        logger: Logger instance
        error: Exception that occurred
        context: Context where error occurred
        user_id: User identifier
    """
    error_msg = f"Error in {context} for user {user_id}: {str(error)}"
    logger.error(error_msg, exc_info=True)


def log_api_call(logger: logging.Logger, api_name: str, success: bool,
                duration: float = None, user_id: str = "guest"):
    """
    Log API calls for monitoring.

    Args:
        logger: Logger instance
        api_name: Name of the API called
        success: Whether the call was successful
        duration: Call duration in seconds
        user_id: User identifier
    """
    status = "SUCCESS" if success else "FAILED"
    message = f"API call to {api_name} {status} for user {user_id}"

    if duration is not None:
        message += f" in {duration:.2f}s"

    if success:
        logger.info(message)
    else:
        logger.warning(message)


def get_log_files() -> list:
    """
    Get list of available log files.

    Returns:
        List of log file paths
    """
    logs_dir = Path("logs")
    if not logs_dir.exists():
        return []

    return [f for f in logs_dir.glob("*.log") if f.is_file()]


def cleanup_old_logs(days: int = 30):
    """
    Clean up log files older than specified days.

    Args:
        days: Number of days to keep logs
    """
    logs_dir = Path("logs")
    if not logs_dir.exists():
        return

    cutoff_time = datetime.now().timestamp() - (days * 24 * 60 * 60)

    for log_file in logs_dir.glob("*.log*"):
        if log_file.stat().st_mtime < cutoff_time:
            try:
                log_file.unlink()
            except OSError:
                pass  # Ignore deletion errors