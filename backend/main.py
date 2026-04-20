from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded

from backend.database import engine, Base, SessionLocal
from backend.models.user import User
from backend.routes import auth, api_keys, inference, admin
from backend.middleware.rate_limiter import limiter, rate_limit_exceeded_handler
from backend.ml_model.loader import load_model

import bcrypt


@asynccontextmanager
async def lifespan(app: FastAPI):
    # =========================
    # 🚀 STARTUP
    # =========================
    print("[INFO] Starting Dog-Cat API Platform...")

    # ✅ Load ML model
    load_model()

    # ✅ Create DB tables
    print("[INFO] Creating database tables...")
    Base.metadata.create_all(bind=engine)

    # ✅ Create default admin user
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@example.com").first()
        if not admin:
            print("[INFO] Creating default admin user...")

            hashed_password = bcrypt.hashpw(
                "admin123".encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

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

            print("✅ Admin created: admin@example.com / admin123")
            print("⚠️ Change password after first login!")
        else:
            print("✅ Admin already exists")

    except Exception as e:
        print(f"❌ Error initializing DB: {e}")
        db.rollback()
    finally:
        db.close()

    print("[INFO] Platform ready!")
    yield

    # =========================
    # 🛑 SHUTDOWN
    # =========================
    print("[INFO] Shutting down...")


# =========================
# 🎯 FASTAPI APP
# =========================
app = FastAPI(
    title="Dog-Cat Classifier API Platform",
    description="""
## 🐶🐱 Dog-Cat Classifier API Platform

A complete API platform powered by a dog/cat image classifier model.

### Features
- 🔑 API Key management
- 💳 Credit-based billing
- 📊 Token & usage monitoring
- 🚦 Rate limiting
- 👤 User & Admin dashboards

### Quick Start
1. Register/Login to get a JWT token
2. Generate an API key from `/keys/generate`
3. Ask admin to top up your credits
4. Call `/v1/classify` with your image and API key

### Authentication
- **User routes**: Bearer JWT token in `Authorization` header
- **Inference**: `X-API-Key` header with your API key
    """,
    version="1.0.0",
    lifespan=lifespan
)

# =========================
# ⚡ RATE LIMITING
# =========================
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

# =========================
# 🌐 CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# 🔌 ROUTERS
# =========================
app.include_router(auth.router)
app.include_router(api_keys.router)
app.include_router(inference.router)
app.include_router(admin.router)


# =========================
# ❤️ HEALTH CHECKS
# =========================
@app.get("/", tags=["Health"])
def root():
    return {
        "name": "Dog-Cat Classifier API Platform",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}