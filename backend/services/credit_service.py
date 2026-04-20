from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from backend.models.user import User
from backend.models.credit_transaction import CreditTransaction


def deduct_credit(user: User, api_key_id: int, db: Session):
    """Deduct 1 credit from user and log the transaction."""
    if user.credits < 1.0:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Insufficient credits. Balance: {user.credits}. Please contact admin for top-up."
        )
    user.credits -= 1.0
    transaction = CreditTransaction(
        user_id=user.id,
        amount=-1.0,
        transaction_type="deduction",
        description="API call - dog/cat classification",
        performed_by_admin_id=None
    )
    db.add(transaction)
    db.commit()
    return user.credits


def topup_credit(user_id: int, amount: float, admin_id: int, db: Session):
    """Add credits to user account. Admin only."""
    if amount <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Amount must be positive")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.credits += amount
    transaction = CreditTransaction(
        user_id=user_id,
        amount=amount,
        transaction_type="topup",
        description=f"Admin credit top-up of {amount} credits",
        performed_by_admin_id=admin_id
    )
    db.add(transaction)
    db.commit()
    db.refresh(user)
    return user


def get_user_balance(user_id: int, db: Session) -> float:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user.credits
