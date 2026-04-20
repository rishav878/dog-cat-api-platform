from fastapi import APIRouter, UploadFile, File, Header, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timezone, date
from typing import Optional
from backend.database import get_db
from backend.models.usage_log import UsageLog
from backend.models.api_key import APIKey
from backend.models.credit_transaction import CreditTransaction
from backend.services.api_key_service import validate_api_key, check_rate_limit
from backend.services.credit_service import deduct_credit
from backend.services.inference_service import run_inference
from backend.services.auth_service import get_current_user
from backend.models.user import User
from backend.utils.error_handler import (
    InsufficientCreditsError, AccountSuspendedError, 
    InvalidImageError, InferenceError, create_http_exception
)

router = APIRouter(prefix="/v1", tags=["Inference"])

ALLOWED_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/gif", "image/bmp", "image/webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/classify")
async def classify_image(
    image: UploadFile = File(...),
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: Session = Depends(get_db)
):
    try:
        # Validate API key
        api_key, user = validate_api_key(x_api_key, db)
        
        # Check account status
        if not user.is_active:
            raise create_http_exception(AccountSuspendedError())
        
        # Check credits
        if user.credits < 1.0:
            raise create_http_exception(InsufficientCreditsError(user.credits))
        
        # Check rate limit
        check_rate_limit(api_key, db)
        
        # Validate image type
        if image.content_type not in ALLOWED_TYPES:
            _log_failed(db, user.id, api_key.id, "Invalid file type")
            raise create_http_exception(InvalidImageError(
                f"Invalid file type: {image.content_type}. Only {', '.join(ALLOWED_TYPES)} allowed.",
                "UNSUPPORTED_FORMAT"
            ))
        
        # Validate image size
        image_bytes = await image.read()
        if len(image_bytes) > MAX_FILE_SIZE:
            _log_failed(db, user.id, api_key.id, "File too large")
            raise create_http_exception(InvalidImageError(
                f"Image too large. Max size: {MAX_FILE_SIZE // (1024*1024)}MB, Got: {len(image_bytes) // (1024*1024)}MB",
                "IMAGE_TOO_LARGE"
            ))
        
        if len(image_bytes) == 0:
            raise create_http_exception(InvalidImageError("Empty file uploaded", "CORRUPTED_FILE"))
        
        # Run inference
        try:
            result = run_inference(image_bytes)
        except Exception as e:
            _log_failed(db, user.id, api_key.id, str(e))
            raise create_http_exception(InferenceError(str(e)))
        
        # Deduct credit and log success
        remaining_credits = deduct_credit(user, api_key.id, db)
        api_key.last_used_at = datetime.now(timezone.utc)
        log = UsageLog(
            user_id=user.id, api_key_id=api_key.id,
            prediction=result["prediction"], confidence=result["confidence"],
            tokens_used=result["tokens_used"], credits_deducted=1.0,
            response_time_ms=result["response_time_ms"],
            image_size_bytes=result["image_size_bytes"], status="success"
        )
        db.add(log)
        db.commit()
        
        return {
            "prediction": result["prediction"], "confidence": result["confidence"],
            "tokens_used": result["tokens_used"], "credits_remaining": remaining_credits,
            "response_time_ms": result["response_time_ms"],
            "image_size_bytes": result["image_size_bytes"],
            "model": "cat-dog-classifier-v1", "status": "success"
        }
        
    except HTTPException:
        # Re-raise HTTP exceptions (already formatted)
        raise
    except Exception as e:
        # Catch any unexpected errors
        raise create_http_exception(InferenceError(f"Unexpected error: {str(e)}"))


@router.get("/my-usage")
def get_my_usage(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(UsageLog).filter(UsageLog.user_id == current_user.id)
    if date_from:
        query = query.filter(UsageLog.timestamp >= datetime.combine(date_from, datetime.min.time()))
    if date_to:
        query = query.filter(UsageLog.timestamp <= datetime.combine(date_to, datetime.max.time()))
    total = query.count()
    logs = query.order_by(desc(UsageLog.timestamp)).offset((page - 1) * limit).limit(limit).all()
    today_start = datetime.combine(date.today(), datetime.min.time())
    calls_today = db.query(UsageLog).filter(UsageLog.user_id == current_user.id, UsageLog.timestamp >= today_start).count()
    total_tokens = db.query(func.sum(UsageLog.tokens_used)).filter(UsageLog.user_id == current_user.id).scalar() or 0
    return {
        "total": total, "calls_today": calls_today, "total_tokens": int(total_tokens),
        "page": page, "limit": limit,
        "data": [{"id": l.id, "timestamp": l.timestamp, "prediction": l.prediction,
                  "confidence": l.confidence, "tokens_used": l.tokens_used,
                  "credits_deducted": l.credits_deducted, "response_time_ms": l.response_time_ms,
                  "image_size_bytes": l.image_size_bytes, "status": l.status,
                  "error_message": l.error_message} for l in logs]
    }


@router.get("/usage-summary")
def get_usage_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    total_calls = db.query(UsageLog).filter(UsageLog.user_id == current_user.id).count()
    total_tokens = db.query(func.sum(UsageLog.tokens_used)).filter(UsageLog.user_id == current_user.id).scalar() or 0
    today_start = datetime.combine(date.today(), datetime.min.time())
    calls_today = db.query(UsageLog).filter(UsageLog.user_id == current_user.id, UsageLog.timestamp >= today_start).count()
    return {"total_calls": total_calls, "total_tokens": int(total_tokens), "calls_today": calls_today}


@router.get("/my-transactions")
def get_my_transactions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    txns = db.query(CreditTransaction).filter(
        CreditTransaction.user_id == current_user.id
    ).order_by(desc(CreditTransaction.created_at)).all()
    return [{"id": t.id, "amount": t.amount, "transaction_type": t.transaction_type,
             "description": t.description, "created_at": t.created_at} for t in txns]


def _log_failed(db: Session, user_id: int, api_key_id: int, error_msg: str):
    log = UsageLog(user_id=user_id, api_key_id=api_key_id, status="failed",
                   error_message=error_msg, credits_deducted=0.0)
    db.add(log)
    db.commit()
