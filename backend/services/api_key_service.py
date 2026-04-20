import secrets
import hashlib
from datetime import datetime, timezone, date
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from backend.models.api_key import APIKey
from backend.models.usage_log import UsageLog
from backend.utils.error_handler import APIKeyError, RateLimitError, create_http_exception


def generate_api_key():
    """Generate a new API key. Returns (raw_key, key_hash, key_prefix)."""
    raw_key = "dc-" + secrets.token_urlsafe(32)
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    key_prefix = raw_key[:10]
    return raw_key, key_hash, key_prefix


def validate_api_key(raw_key: str, db: Session):
    """Validate API key and return (api_key_obj, user_obj) or raise 401."""
    if not raw_key:
        raise create_http_exception(APIKeyError("API key is required", "MISSING_API_KEY"))
    
    if not raw_key.startswith("dc-") or len(raw_key) < 10:
        raise create_http_exception(APIKeyError("Invalid API key format", "MALFORMED_API_KEY"))
    
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    api_key = db.query(APIKey).filter(
        APIKey.key_hash == key_hash,
        APIKey.is_active == True
    ).first()
    
    if api_key is None:
        raise create_http_exception(APIKeyError("Invalid or inactive API key"))
    
    user = api_key.user
    if not user:
        raise create_http_exception(APIKeyError("API key has no associated user", "ORPHANED_API_KEY"))
    
    return api_key, user


def check_rate_limit(api_key: APIKey, db: Session):
    """Check if API key has exceeded daily rate limit."""
    today_start = datetime.combine(date.today(), datetime.min.time())
    calls_today = db.query(UsageLog).filter(
        UsageLog.api_key_id == api_key.id,
        UsageLog.timestamp >= today_start,
        UsageLog.status == "success"
    ).count()
    if calls_today >= api_key.rate_limit_per_day:
        raise create_http_exception(RateLimitError(api_key.rate_limit_per_day, calls_today))
    return calls_today


def get_calls_today(api_key_id: int, db: Session) -> int:
    today_start = datetime.combine(date.today(), datetime.min.time())
    return db.query(UsageLog).filter(
        UsageLog.api_key_id == api_key_id,
        UsageLog.timestamp >= today_start
    ).count()
