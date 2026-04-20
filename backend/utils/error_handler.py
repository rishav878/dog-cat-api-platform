"""
Comprehensive Error Handling System for Dog-Cat API Platform
"""
from fastapi import HTTPException, status
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class APIError(Exception):
    """Base API Error class"""
    def __init__(self, message: str, status_code: int, error_code: str = None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)

class APIKeyError(APIError):
    """API Key related errors"""
    def __init__(self, message: str, error_code: str = "INVALID_API_KEY"):
        super().__init__(message, status.HTTP_401_UNAUTHORIZED, error_code)

class InsufficientCreditsError(APIError):
    """Insufficient credits error"""
    def __init__(self, balance: float, error_code: str = "INSUFFICIENT_CREDITS"):
        message = f"Insufficient credits. Balance: {balance:.2f}. Contact admin."
        super().__init__(message, status.HTTP_402_PAYMENT_REQUIRED, error_code)
        self.balance = balance

class AccountSuspendedError(APIError):
    """Account suspended error"""
    def __init__(self, error_code: str = "ACCOUNT_SUSPENDED"):
        super().__init__("Account is suspended. Contact admin.", status.HTTP_403_FORBIDDEN, error_code)

class RateLimitError(APIError):
    """Rate limit exceeded error"""
    def __init__(self, limit: int, used: int, error_code: str = "RATE_LIMIT_EXCEEDED"):
        message = f"Rate limit exceeded. Limit: {limit} calls/day. Used: {used}."
        super().__init__(message, status.HTTP_429_TOO_MANY_REQUESTS, error_code)
        self.limit = limit
        self.used = used

class InvalidImageError(APIError):
    """Invalid image file error"""
    def __init__(self, message: str, error_code: str = "INVALID_IMAGE"):
        super().__init__(message, status.HTTP_400_BAD_REQUEST, error_code)

class InferenceError(APIError):
    """Inference/Model prediction error"""
    def __init__(self, message: str, error_code: str = "INFERENCE_ERROR"):
        super().__init__(f"Inference failed: {message}", status.HTTP_500_INTERNAL_SERVER_ERROR, error_code)

def handle_api_error(error: APIError) -> Dict[str, Any]:
    """Convert APIError to standardized response format"""
    response = {
        "error": True,
        "error_code": error.error_code,
        "message": error.message,
        "status_code": error.status_code
    }
    
    # Add specific error details
    if isinstance(error, InsufficientCreditsError):
        response["credits_balance"] = error.balance
    elif isinstance(error, RateLimitError):
        response["rate_limit"] = error.limit
        response["calls_used"] = error.used
    
    logger.error(f"API Error: {error.error_code} - {error.message}")
    return response

def create_http_exception(error: APIError) -> HTTPException:
    """Convert APIError to FastAPI HTTPException"""
    response_data = handle_api_error(error)
    return HTTPException(
        status_code=error.status_code,
        detail=response_data
    )

# Error code mapping for documentation
ERROR_CODES = {
    401: {
        "INVALID_API_KEY": "API key is invalid, missing, or deactivated",
        "MALFORMED_API_KEY": "API key format is incorrect",
        "EXPIRED_API_KEY": "API key has expired"
    },
    402: {
        "INSUFFICIENT_CREDITS": "User doesn't have enough credits for this request",
        "PAYMENT_REQUIRED": "Payment required to continue using the service"
    },
    403: {
        "ACCOUNT_SUSPENDED": "User account has been suspended by admin",
        "ACCESS_DENIED": "User doesn't have permission to access this resource"
    },
    429: {
        "RATE_LIMIT_EXCEEDED": "Daily API call limit has been exceeded",
        "TOO_MANY_REQUESTS": "Too many requests in short time period"
    },
    400: {
        "INVALID_IMAGE": "Uploaded file is not a valid image",
        "IMAGE_TOO_LARGE": "Image file size exceeds maximum limit (10MB)",
        "UNSUPPORTED_FORMAT": "Image format not supported",
        "CORRUPTED_FILE": "Image file is corrupted or unreadable"
    },
    500: {
        "INFERENCE_ERROR": "Model prediction failed",
        "MODEL_LOAD_ERROR": "Failed to load the AI model",
        "PREPROCESSING_ERROR": "Image preprocessing failed",
        "INTERNAL_ERROR": "Internal server error occurred"
    }
}

def get_error_documentation() -> Dict[str, Any]:
    """Get formatted error documentation for API docs"""
    return {
        "error_codes": ERROR_CODES,
        "usage": "All errors return JSON with error details",
        "format": {
            "error": True,
            "error_code": "string",
            "message": "string",
            "status_code": "number",
            "additional_details": "object (varies by error type)"
        }
    }
