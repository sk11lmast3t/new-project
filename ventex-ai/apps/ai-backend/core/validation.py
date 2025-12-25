"""
Input Validation Module - Request sanitization and validation.

Provides utilities for:
- Sanitizing user input
- Validating request parameters
- Length constraints
- Type validation
"""

import re
import logging
from enum import Enum

logger = logging.getLogger(__name__)

# Configuration limits
MAX_PROMPT_LENGTH = 1000
MIN_PROMPT_LENGTH = 5
MAX_SCENE_OBJECTS = 20
MAX_PROMPT_DESCRIPTION_LENGTH = 200


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


class InputType(Enum):
    """Types of input validation."""
    SCENE_DESCRIPTION = "scene_description"
    IMAGE_PROMPT = "image_prompt"
    FILE_PATH = "file_path"


def sanitize_text(text):
    """
    Sanitize text input by removing potentially harmful content.
    
    Args:
        text (str): Input text to sanitize
    
    Returns:
        str: Sanitized text
    
    Raises:
        ValidationError: If text contains disallowed patterns
    """
    if not isinstance(text, str):
        raise ValidationError("Input must be a string")
    
    text = text.strip()
    
    # Remove control characters
    text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Check for SQL injection patterns (basic)
    dangerous_patterns = [
        r"(\b(DROP|DELETE|INSERT|UPDATE|UNION|SELECT)\b).*?;",  # SQL keywords
        r"<script[^>]*>.*?</script>",  # JavaScript
        r"javascript:",  # JS protocol
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            logger.warning(f"Potentially malicious pattern detected: {pattern}")
            raise ValidationError(f"Input contains disallowed content")
    
    return text


def validate_scene_description(scene_description):
    """
    Validate a scene description input.
    
    Args:
        scene_description (str): Scene description to validate
    
    Returns:
        str: Validated and sanitized scene description
    
    Raises:
        ValidationError: If validation fails
    """
    if scene_description is None:
        raise ValidationError("Scene description cannot be None")
    
    if not isinstance(scene_description, str):
        raise ValidationError("Scene description must be a string")
    
    scene_description = sanitize_text(scene_description)
    
    if len(scene_description) < MIN_PROMPT_LENGTH:
        raise ValidationError(
            f"Scene description too short. Minimum {MIN_PROMPT_LENGTH} characters required."
        )
    
    if len(scene_description) > MAX_PROMPT_LENGTH:
        raise ValidationError(
            f"Scene description too long. Maximum {MAX_PROMPT_LENGTH} characters allowed. "
            f"Current length: {len(scene_description)}"
        )
    
    logger.debug(f"Scene description validated: {len(scene_description)} characters")
    return scene_description


def validate_gallery_data(gallery_data):
    """
    Validate gallery data structure.
    
    Args:
        gallery_data (list): List of gallery items
    
    Returns:
        list: Validated gallery data
    
    Raises:
        ValidationError: If validation fails
    """
    if gallery_data is None:
        return []
    
    if not isinstance(gallery_data, list):
        raise ValidationError("Gallery data must be a list")
    
    if len(gallery_data) > MAX_SCENE_OBJECTS:
        raise ValidationError(
            f"Too many objects in gallery. Maximum {MAX_SCENE_OBJECTS} allowed."
        )
    
    # Validate each item
    validated_items = []
    for i, item in enumerate(gallery_data):
        if not isinstance(item, dict):
            raise ValidationError(f"Gallery item {i} must be a dictionary")
        
        required_fields = ["title"]
        for field in required_fields:
            if field not in item:
                raise ValidationError(f"Gallery item {i} missing required field: {field}")
        
        # Validate title
        if not isinstance(item["title"], str):
            raise ValidationError(f"Gallery item {i} title must be a string")
        
        if len(item["title"]) > MAX_PROMPT_DESCRIPTION_LENGTH:
            item["title"] = item["title"][:MAX_PROMPT_DESCRIPTION_LENGTH]
        
        validated_items.append(item)
    
    logger.debug(f"Gallery data validated: {len(validated_items)} items")
    return validated_items


def validate_file_path(file_path):
    """
    Validate and sanitize file paths.
    
    Args:
        file_path (str): File path to validate
    
    Returns:
        str: Validated file path
    
    Raises:
        ValidationError: If validation fails
    """
    if file_path is None:
        raise ValidationError("File path cannot be None")
    
    if not isinstance(file_path, str):
        raise ValidationError("File path must be a string")
    
    # Prevent directory traversal attacks
    if ".." in file_path:
        raise ValidationError("Path traversal not allowed")
    
    if file_path.startswith("/"):
        raise ValidationError("Absolute paths not allowed")
    
    logger.debug(f"File path validated: {file_path}")
    return file_path


def validate_request_limits(input_length, max_length=MAX_PROMPT_LENGTH):
    """
    Validate that input is within size limits.
    
    Args:
        input_length (int): Length of input
        max_length (int): Maximum allowed length
    
    Returns:
        bool: True if within limits
    
    Raises:
        ValidationError: If exceeds limits
    """
    if input_length > max_length:
        raise ValidationError(
            f"Request exceeds maximum size. Max: {max_length}, Got: {input_length}"
        )
    return True


class RequestValidator:
    """Centralized request validation."""
    
    @staticmethod
    def validate_scene_input(scene_description, gallery_data=None):
        """
        Validate complete scene input request.
        
        Args:
            scene_description (str): Scene description
            gallery_data (list): Optional existing gallery data
        
        Returns:
            dict: Validated input data
        
        Raises:
            ValidationError: If any validation fails
        """
        result = {
            "scene_description": validate_scene_description(scene_description),
            "gallery_data": validate_gallery_data(gallery_data) if gallery_data else [],
        }
        logger.info("Scene input validated successfully")
        return result
    
    @staticmethod
    def validate_export_request(gallery_data, output_path):
        """
        Validate export request.
        
        Args:
            gallery_data (list): Gallery items to export
            output_path (str): Output directory path
        
        Returns:
            dict: Validated export request
        
        Raises:
            ValidationError: If validation fails
        """
        result = {
            "gallery_data": validate_gallery_data(gallery_data),
            "output_path": validate_file_path(output_path),
        }
        logger.info("Export request validated successfully")
        return result
