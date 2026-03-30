"""
Validation utilities for EcoMind AI
"""
import re
from typing import Tuple, List, Optional
from .constants import FOCUS_AREAS, MAX_MESSAGE_LENGTH, ALLOWED_EXTENSIONS, MAX_FILE_SIZE


def validate_focus_areas(focus_areas: List[str]) -> Tuple[bool, str]:
    """
    Validate focus areas selection.

    Args:
        focus_areas: List of selected focus areas

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not focus_areas:
        return False, "Selecteer minimaal één focusgebied."

    if len(focus_areas) > 4:
        return False, "Selecteer maximaal 4 focusgebieden."

    # Check if all selected areas are valid
    invalid_areas = [area for area in focus_areas if area not in FOCUS_AREAS]
    if invalid_areas:
        return False, f"Ongeldige focusgebieden: {', '.join(invalid_areas)}"

    return True, ""


def validate_textarea_input(text: str, field_name: str, max_length: int = 1000) -> Tuple[bool, str]:
    """
    Validate textarea input.

    Args:
        text: Input text to validate
        field_name: Name of the field for error messages
        max_length: Maximum allowed length

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not text or not text.strip():
        return True, ""  # Optional fields can be empty

    text = text.strip()

    if len(text) > max_length:
        return False, f"{field_name} mag maximaal {max_length} karakters bevatten."

    # Check for potentially harmful content
    if contains_suspicious_content(text):
        return False, f"{field_name} bevat ongeldige karakters of content."

    return True, ""


def validate_message_length(message: str) -> Tuple[bool, str]:
    """
    Validate chat message length.

    Args:
        message: Message to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not message or not message.strip():
        return False, "Bericht mag niet leeg zijn."

    if len(message) > MAX_MESSAGE_LENGTH:
        return False, f"Bericht mag maximaal {MAX_MESSAGE_LENGTH} karakters bevatten."

    return True, ""


def validate_file_upload(file) -> Tuple[bool, str]:
    """
    Validate uploaded file.

    Args:
        file: Streamlit uploaded file object

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not file:
        return False, "Geen bestand geselecteerd."

    # Check file size
    if file.size > MAX_FILE_SIZE:
        return False, f"Bestand is te groot. Maximum grootte is {MAX_FILE_SIZE // (1024*1024)}MB."

    # Check file extension
    file_name = file.name.lower()
    if not any(file_name.endswith(ext) for ext in ALLOWED_EXTENSIONS):
        return False, f"Bestandstype niet ondersteund. Toegestane types: {', '.join(ALLOWED_EXTENSIONS)}"

    return True, ""


def validate_age(age: int) -> Tuple[bool, str]:
    """
    Validate age input.

    Args:
        age: Age to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    from .constants import AGE_MIN, AGE_MAX

    if not isinstance(age, int):
        return False, "Leeftijd moet een geheel getal zijn."

    if age < AGE_MIN:
        return False, f"Leeftijd moet minimaal {AGE_MIN} jaar zijn."

    if age > AGE_MAX:
        return False, f"Leeftijd mag maximaal {AGE_MAX} jaar zijn."

    return True, ""


def validate_temperature(temp: float) -> Tuple[bool, str]:
    """
    Validate temperature parameter.

    Args:
        temp: Temperature value to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    from .constants import MIN_TEMPERATURE, MAX_TEMPERATURE

    if not isinstance(temp, (int, float)):
        return False, "Temperatuur moet een getal zijn."

    if temp < MIN_TEMPERATURE:
        return False, f"Temperatuur moet minimaal {MIN_TEMPERATURE} zijn."

    if temp > MAX_TEMPERATURE:
        return False, f"Temperatuur mag maximaal {MAX_TEMPERATURE} zijn."

    return True, ""


def contains_suspicious_content(text: str) -> bool:
    """
    Check for potentially suspicious content in text.

    Args:
        text: Text to check

    Returns:
        True if suspicious content is found
    """
    # Check for script injection attempts
    suspicious_patterns = [
        r'<script[^>]*>.*?</script>',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe[^>]*>.*?</iframe>',
        r'<object[^>]*>.*?</object>',
        r'<embed[^>]*>.*?</embed>',
    ]

    text_lower = text.lower()
    for pattern in suspicious_patterns:
        if re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL):
            return True

    return False


def sanitize_text_input(text: str) -> str:
    """
    Sanitize text input by removing potentially harmful content.

    Args:
        text: Text to sanitize

    Returns:
        Sanitized text
    """
    if not text:
        return ""

    # Remove script tags and similar
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'<[^>]+>', '', text)  # Remove all HTML tags

    # Remove javascript: and similar
    text = re.sub(r'javascript:', '', text, flags=re.IGNORECASE)
    text = re.sub(r'on\w+\s*=', '', text, flags=re.IGNORECASE)

    return text.strip()