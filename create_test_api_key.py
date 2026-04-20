#!/usr/bin/env python3
"""
Create a test API key for testing classification endpoint
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.database import SessionLocal
from backend.models.user import User
from backend.models.api_key import APIKey
import secrets

def create_test_api_key():
    """Create a test API key for admin user"""
    db = SessionLocal()
    try:
        # Get admin user
        admin = db.query(User).filter(User.email == "admin@example.com").first()
        if admin:
            # Generate API key using the same method as the service
            raw_key = "dc-" + secrets.token_urlsafe(32)
            import hashlib
            key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
            key_prefix = raw_key[:10]
            
            # Create API key
            api_key = APIKey(
                key_hash=key_hash,
                key_prefix=key_prefix,
                key_name="Test Key",
                user_id=admin.id,
                is_active=True
            )
            
            db.add(api_key)
            db.commit()
            print(f"Test API key created: {raw_key}")
            print(f"User: {admin.name} ({admin.email})")
        else:
            print("Admin user not found!")
            
    except Exception as e:
        print(f"Error creating API key: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_api_key()
