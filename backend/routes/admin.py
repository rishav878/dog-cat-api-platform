from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, date, timedelta
from backend.database import get_db
from backend.models.user import User
from backend.models.api_key import APIKey
from backend.models.usage_log import UsageLog
from backend.models.credit_transaction import CreditTransaction
from backend.services.auth_service import get_current_admin, hash_password
from backend.services.credit_service import topup_credit

router = APIRouter(prefix="/admin", tags=["Admin"])


class CreateUserRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "user"


class TopupRequest(BaseModel):
    amount: float


@router.get("/users")
def get_all_users(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    users = db.query(User).order_by(desc(User.created_at)).all()
    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "credits": u.credits,
            "is_active": u.is_active,
            "created_at": u.created_at,
            "total_calls": db.query(UsageLog).filter(UsageLog.user_id == u.id).count(),
            "total_tokens": db.query(func.sum(UsageLog.tokens_used)).filter(UsageLog.user_id == u.id).scalar() or 0
        }
        for u in users
    ]


@router.post("/users/create")
def create_user(req: CreateUserRequest, db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    if req.role not in ["user", "admin"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role must be 'user' or 'admin'")
    user = User(
        name=req.name,
        email=req.email,
        password_hash=hash_password(req.password),
        role=req.role,
        credits=0.0,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "User created successfully", "user_id": user.id, "email": user.email}


@router.post("/users/{user_id}/topup")
def topup_user_credits(user_id: int, req: TopupRequest, db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    user = topup_credit(user_id, req.amount, admin.id, db)
    return {"message": f"Successfully added {req.amount} credits to {user.name}", "new_balance": user.credits}


@router.put("/users/{user_id}/toggle-status")
def toggle_user_status(user_id: int, db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.role == "admin":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot suspend admin accounts")
    user.is_active = not user.is_active
    db.commit()
    state = "activated" if user.is_active else "suspended"
    return {"message": f"User {user.name} has been {state}", "is_active": user.is_active}


@router.get("/usage")
def get_all_usage(
    user_id: Optional[int] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    prediction: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    query = db.query(UsageLog)
    if user_id:
        query = query.filter(UsageLog.user_id == user_id)
    if date_from:
        query = query.filter(UsageLog.timestamp >= datetime.combine(date_from, datetime.min.time()))
    if date_to:
        query = query.filter(UsageLog.timestamp <= datetime.combine(date_to, datetime.max.time()))
    if prediction:
        query = query.filter(UsageLog.prediction == prediction)
    if status_filter:
        query = query.filter(UsageLog.status == status_filter)

    total = query.count()
    logs = query.order_by(desc(UsageLog.timestamp)).offset((page - 1) * limit).limit(limit).all()

    result = []
    for log in logs:
        user = db.query(User).filter(User.id == log.user_id).first()
        result.append({
            "id": log.id,
            "user_id": log.user_id,
            "user_name": user.name if user else "Unknown",
            "user_email": user.email if user else "Unknown",
            "api_key_id": log.api_key_id,
            "timestamp": log.timestamp,
            "prediction": log.prediction,
            "confidence": log.confidence,
            "tokens_used": log.tokens_used,
            "credits_deducted": log.credits_deducted,
            "response_time_ms": log.response_time_ms,
            "image_size_bytes": log.image_size_bytes,
            "status": log.status,
            "error_message": log.error_message
        })
    return {"total": total, "page": page, "limit": limit, "data": result}


@router.get("/transactions")
def get_all_transactions(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    total = db.query(CreditTransaction).count()
    txns = db.query(CreditTransaction).order_by(desc(CreditTransaction.created_at)).offset((page - 1) * limit).limit(limit).all()
    result = []
    for t in txns:
        user = db.query(User).filter(User.id == t.user_id).first()
        admin_user = db.query(User).filter(User.id == t.performed_by_admin_id).first() if t.performed_by_admin_id else None
        result.append({
            "id": t.id,
            "user_id": t.user_id,
            "user_name": user.name if user else "Unknown",
            "user_email": user.email if user else "Unknown",
            "amount": t.amount,
            "transaction_type": t.transaction_type,
            "description": t.description,
            "performed_by": admin_user.name if admin_user else "System",
            "created_at": t.created_at
        })
    return {"total": total, "page": page, "limit": limit, "data": result}


@router.get("/stats")
def get_platform_stats(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    now = datetime.utcnow()
    today_start = datetime.combine(date.today(), datetime.min.time())
    week_start = today_start - timedelta(days=7)
    month_start = today_start - timedelta(days=30)

    total_users = db.query(User).filter(User.role == "user").count()
    active_users = db.query(User).filter(User.role == "user", User.is_active == True).count()
    total_calls = db.query(UsageLog).count()
    total_tokens = db.query(func.sum(UsageLog.tokens_used)).scalar() or 0
    total_credits_issued = db.query(func.sum(CreditTransaction.amount)).filter(CreditTransaction.transaction_type == "topup").scalar() or 0
    total_credits_consumed = abs(db.query(func.sum(CreditTransaction.amount)).filter(CreditTransaction.transaction_type == "deduction").scalar() or 0)
    calls_today = db.query(UsageLog).filter(UsageLog.timestamp >= today_start).count()
    calls_week = db.query(UsageLog).filter(UsageLog.timestamp >= week_start).count()
    calls_month = db.query(UsageLog).filter(UsageLog.timestamp >= month_start).count()
    success_calls = db.query(UsageLog).filter(UsageLog.status == "success").count()
    avg_response = db.query(func.avg(UsageLog.response_time_ms)).filter(UsageLog.status == "success").scalar() or 0

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_api_calls": total_calls,
        "total_tokens_used": int(total_tokens),
        "total_credits_issued": round(total_credits_issued, 2),
        "total_credits_consumed": round(total_credits_consumed, 2),
        "calls_today": calls_today,
        "calls_this_week": calls_week,
        "calls_this_month": calls_month,
        "success_rate": round((success_calls / total_calls * 100) if total_calls > 0 else 0, 2),
        "avg_response_time_ms": round(avg_response, 1)
    }


@router.get("/api-keys")
def get_all_api_keys(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    keys = db.query(APIKey).order_by(desc(APIKey.created_at)).all()
    result = []
    for k in keys:
        user = db.query(User).filter(User.id == k.user_id).first()
        today_start = datetime.combine(date.today(), datetime.min.time())
        calls_today = db.query(UsageLog).filter(UsageLog.api_key_id == k.id, UsageLog.timestamp >= today_start).count()
        total_calls = db.query(UsageLog).filter(UsageLog.api_key_id == k.id).count()
        result.append({
            "id": k.id,
            "user_name": user.name if user else "Unknown",
            "user_email": user.email if user else "Unknown",
            "key_name": k.key_name,
            "key_prefix": k.key_prefix + "...",
            "rate_limit_per_day": k.rate_limit_per_day,
            "calls_today": calls_today,
            "total_calls": total_calls,
            "is_active": k.is_active,
            "created_at": k.created_at,
            "last_used_at": k.last_used_at
        })
    return result
