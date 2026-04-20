# 🐾 Dog-Cat Classifier API Platform

A full-stack AI API platform (similar to OpenAI API) powered by your own dog/cat image classifier model. Features API key management, credit system, token usage monitoring, and separate user + admin dashboards.

---

## 🏗️ Architecture

```
dog-cat-api-platform/
├── backend/               ← FastAPI (port 8000)
│   ├── main.py            ← App entry point
│   ├── config.py          ← Settings from .env
│   ├── database.py        ← SQLAlchemy + MySQL
│   ├── models/            ← ORM models (User, APIKey, UsageLog, CreditTransaction)
│   ├── routes/            ← API endpoints (auth, keys, inference, admin)
│   ├── services/          ← Business logic
│   ├── middleware/        ← Rate limiter
│   └── ml_model/         ← Model loader + predictor
├── frontend/
│   ├── user_dashboard.py  ← Streamlit user app (port 8501)
│   └── admin_dashboard.py ← Streamlit admin app (port 8502)
├── database/
│   └── schema.sql         ← MySQL table definitions
├── cat_dog_model.keras    ← YOUR model goes here
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚡ Quick Setup

### 1. Prerequisites
- Python 3.10+
- MySQL 8.0+
- Your `cat_dog_model.keras` file

### 2. Clone & Install
```bash
cd dog-cat-api-platform
pip install -r requirements.txt
```

### 3. Place your model
```bash
# Copy your model file to the project root
cp /path/to/your/cat_dog_model.keras ./cat_dog_model.keras
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env with your MySQL credentials and a strong SECRET_KEY
```

Your `.env` file:
```
DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/dogcat_api
SECRET_KEY=change-this-to-a-random-32-char-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
MODEL_PATH=cat_dog_model.keras
ADMIN_EMAIL=admin@example.com
```

### 5. Create MySQL database & tables
```bash
mysql -u root -p < database/schema.sql
```

### 6. Run all 3 services (3 separate terminals)

**Terminal 1 — Backend API:**
```bash
bash run_backend.sh
# → http://localhost:8000
# → Swagger docs: http://localhost:8000/docs
```

**Terminal 2 — User Dashboard:**
```bash
bash run_user_dashboard.sh
# → http://localhost:8501
```

**Terminal 3 — Admin Dashboard:**
```bash
bash run_admin_dashboard.sh
# → http://localhost:8502
```

---

## 🔐 Default Admin Account

The schema creates a default admin. **Change the password immediately!**

| Field | Value |
|---|---|
| Email | `admin@example.com` |
| Password | `admin123` |

To change it, login to admin dashboard and update via the API, or run:
```sql
-- Generate a new hash with Python first:
-- python -c "from passlib.context import CryptContext; print(CryptContext(schemes=['bcrypt']).hash('yournewpassword'))"
UPDATE users SET password_hash='<new_hash>' WHERE email='admin@example.com';
```

---

## 🚀 API Usage

### Step 1: Register or Login
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name": "John", "email": "john@example.com", "password": "mypassword"}'
```

### Step 2: Generate an API Key (using JWT token from login)
```bash
curl -X POST http://localhost:8000/keys/generate \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"key_name": "My Key", "rate_limit_per_day": 100}'
```

### Step 3: Ask admin to top up credits
Admin logs in at `http://localhost:8502` → Users → Add Credits

### Step 4: Classify an image
```bash
curl -X POST http://localhost:8000/v1/classify \
  -H "X-API-Key: dc-your-api-key-here" \
  -F "image=@/path/to/dog.jpg"
```

**Response:**
```json
{
  "prediction": "dog",
  "confidence": 0.9732,
  "tokens_used": 22,
  "credits_remaining": 49.0,
  "response_time_ms": 134,
  "image_size_bytes": 48291,
  "model": "cat-dog-classifier-v1",
  "status": "success"
}
```

### Python SDK Example
```python
import requests

API_KEY = "dc-your-api-key-here"
BASE_URL = "http://localhost:8000"

def classify_image(image_path: str) -> dict:
    with open(image_path, "rb") as f:
        response = requests.post(
            f"{BASE_URL}/v1/classify",
            headers={"X-API-Key": API_KEY},
            files={"image": f}
        )
    return response.json()

# Usage
result = classify_image("my_dog.jpg")
print(f"It's a {result['prediction']}! ({result['confidence']:.1%} confident)")
print(f"Tokens used: {result['tokens_used']}")
print(f"Credits left: {result['credits_remaining']}")
```

---

## 📊 Features Summary

### User Dashboard (port 8501)
- ✅ Register / Login
- ✅ View credit balance & usage stats
- ✅ Generate & revoke API keys
- ✅ View usage logs with token tracking
- ✅ View credit transaction history
- ✅ API documentation with code examples

### Admin Dashboard (port 8502)
- ✅ Platform-wide KPIs & charts
- ✅ View & manage all users
- ✅ Top up credits for any user
- ✅ Suspend / activate accounts
- ✅ Create user accounts manually
- ✅ Full usage log monitor with filters
- ✅ All credit transaction history
- ✅ All API keys overview

### API Features
- ✅ JWT authentication for dashboard routes
- ✅ API key authentication for inference
- ✅ Per-call credit deduction
- ✅ Token usage tracking (image pixels / 1000)
- ✅ Rate limiting (per day per key + global 200/min)
- ✅ Full request logging (prediction, confidence, tokens, response time)

---

## 🔧 Troubleshooting

**MySQL connection error:**
```bash
# Check MySQL is running
sudo systemctl start mysql
# Verify your DATABASE_URL in .env
```

**Model not found warning:**
```
# Platform will use a dummy random predictor for testing
# Place cat_dog_model.keras in the project root to use real model
```

**Port already in use:**
```bash
# Kill process on port
lsof -ti:8000 | xargs kill -9
```

**Module not found errors:**
```bash
# Always run from project root
cd dog-cat-api-platform
python -m uvicorn backend.main:app --reload
```
