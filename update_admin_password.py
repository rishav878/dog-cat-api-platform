#!/usr/bin/env python3
"""
Update admin password in database to match .env ADMIN_PASSWORD
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.database import SessionLocal
from backend.models.user import User
from backend.config import settings
import bcrypt

def update_admin_password():
    """Update admin password to match .env ADMIN_PASSWORD"""
    db = SessionLocal()
    try:
        # Get admin user
        admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
        if admin:
            # Get password from settings
            admin_password = settings.ADMIN_PASSWORD
            # Hash the new password
            hashed_password = bcrypt.hashpw(admin_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            # Update password
            admin.password_hash = hashed_password
            db.commit()
            print(f"✅ Admin password updated successfully!")
            print(f"   Email: {settings.ADMIN_EMAIL}")
            print(f"   New Password: {admin_password}")
        else:
            print("❌ Admin user not found!")
            
    except Exception as e:
        print(f"❌ Error updating admin password: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    update_admin_password()
