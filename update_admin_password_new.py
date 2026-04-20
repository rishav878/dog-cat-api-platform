#!/usr/bin/env python3
"""
Update admin password to use new SHA-256 hashing
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.database import SessionLocal
from backend.models.user import User
from backend.services.auth_service import hash_password
from backend.config import settings

def update_admin_password():
    """Update admin password with new hashing method"""
    db = SessionLocal()
    try:
        # Get admin user
        admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
        if admin:
            # Hash the password with new method
            hashed_password = hash_password(settings.ADMIN_PASSWORD)
            
            # Update password
            admin.password_hash = hashed_password
            db.commit()
            print(f"Admin password updated with new hashing method!")
        else:
            print("Admin user not found!")
            
    except Exception as e:
        print(f"Error updating admin password: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    update_admin_password()
