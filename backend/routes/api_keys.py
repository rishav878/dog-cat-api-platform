from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from backend.database import get_db
from backend.models.user import User
from backend.models.api_key import APIKey
from backend.services.auth_service import get_current_user
from backend.services.api_key_service import generate_api_key, get_calls_today

router = APIRouter(prefix="/keys", tags=["API Keys"])


class GenerateKeyRequest(BaseModel):
    key_name: str
    rate_limit_per_day: Optional[int] = 100


@router.post("/generate")
def generate_key(req: GenerateKeyRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if req.rate_limit_per_day < 1 or req.rate_limit_per_day > 10000:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rate limit must be between 1 and 10000")
    existing_count = db.query(APIKey).filter(APIKey.user_id == current_user.id, APIKey.is_active == True).count()
    if existing_count >= 10:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Maximum 10 active API keys allowed")
    raw_key, key_hash, key_prefix = generate_api_key()
    api_key = APIKey(
        user_id=current_user.id,
        key_name=req.key_name,
        key_hash=key_hash,
        key_prefix=key_prefix,
        rate_limit_per_day=req.rate_limit_per_day,
        is_active=True
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return {
        "message": "API key generated. Save this key now — it will NEVER be shown again!",
        "api_key": raw_key,
        "key_id": api_key.id,
        "key_name": api_key.key_name,
        "key_prefix": api_key.key_prefix,
        "rate_limit_per_day": api_key.rate_limit_per_day
    }


@router.get("/list")
def list_keys(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    keys = db.query(APIKey).filter(APIKey.user_id == current_user.id).all()
    result = []
    for k in keys:
        calls_today = get_calls_today(k.id, db)
        result.append({
            "id": k.id,
            "key_name": k.key_name,
            "key_prefix": k.key_prefix + "...",
            "rate_limit_per_day": k.rate_limit_per_day,
            "calls_today": calls_today,
            "is_active": k.is_active,
            "created_at": k.created_at,
            "last_used_at": k.last_used_at
        })
    return result


@router.delete("/{key_id}/revoke")
def revoke_key(key_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    api_key = db.query(APIKey).filter(APIKey.id == key_id, APIKey.user_id == current_user.id).first()
    if not api_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found")
    api_key.is_active = False
    db.commit()
    return {"message": f"API key '{api_key.key_name}' has been revoked successfully"}
