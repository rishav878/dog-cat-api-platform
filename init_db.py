#!/usr/bin/env python3
"""
Initialize SQLite database with tables and default admin user
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.database import engine, Base, SessionLocal
from backend.models.user import User
from backend.models.api_key import APIKey
from backend.models.usage_log import UsageLog
from backend.models.credit_transaction import CreditTransaction
from passlib.context import CryptContext

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def init_database():
    """Create all tables and default admin user"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    # Create default admin user
    db = SessionLocal()
    try:
        # Check if admin already exists
        admin_exists = db.query(User).filter(User.email == "admin@example.com").first()
        if not admin_exists:
            print("Creating default admin user...")
            admin_password = "admin123"
            # Use bcrypt directly to avoid passlib issues
            import bcrypt
            hashed_password = bcrypt.hashpw(admin_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            admin_user = User(
                name="Admin",
                email="admin@example.com",
                password_hash=hashed_password,
                role="admin",
                credits=999999.0,
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print(f"✅ Admin user created: admin@example.com / {admin_password}")
            print("⚠️  Please change the admin password after first login!")
        else:
            print("✅ Admin user already exists")
            
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()
    
    print("✅ Database initialization complete!")

if __name__ == "__main__":
    init_database()
