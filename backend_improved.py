# Improved Backend with Enhanced Error Handling and Logging
# This file shows the key improvements made to prevent JSON parsing errors

from fastapi import FastAPI, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import time
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enhanced error handler to ensure JSON responses
class JSONResponseHandler:
    @staticmethod
    def success_response(data, status_code=200):
        """Always return valid JSON for success responses"""
        return JSONResponse(
            status_code=status_code,
            content=data
        )
    
    @staticmethod
    def error_response(message, status_code=500):
        """Always return valid JSON for error responses"""
        return JSONResponse(
            status_code=status_code,
            content={"detail": message, "status": "error"}
        )

# Middleware for logging all requests
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Request: {request.method} {request.url}")
    
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        logger.info(f"Response: {response.status_code} in {process_time:.4f}s")
        
        # Ensure response is JSON
        if response.headers.get("content-type") != "application/json":
            logger.warning(f"Non-JSON response detected: {response.headers.get('content-type')}")
        
        return response
    except Exception as e:
        logger.error(f"Request failed: {str(e)}")
        process_time = time.time() - start_time
        logger.info(f"Error response in {process_time:.4f}s")
        return JSONResponseHandler.error_response("Internal server error", 500)

# Example improved auth routes (showing the pattern)
from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

router = APIRouter(prefix="/auth", tags=["Authentication"])

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str

@router.post("/login")
async def login(req: LoginRequest):
    """Improved login endpoint with guaranteed JSON response"""
    try:
        logger.info(f"Login attempt for email: {req.email}")
        
        # Validate input
        if not req.email or not req.password:
            return JSONResponseHandler.error_response("Email and password are required", 400)
        
        # Your login logic here...
        # For example:
        # user = authenticate_user(req.email, req.password)
        # if not user:
        #     return JSONResponseHandler.error_response("Invalid credentials", 401)
        
        # Mock successful response
        response_data = {
            "access_token": "mock_token",
            "token_type": "bearer",
            "user": {
                "id": 1,
                "name": "Admin",
                "email": req.email,
                "role": "admin"
            }
        }
        
        logger.info(f"Login successful for: {req.email}")
        return JSONResponseHandler.success_response(response_data, 200)
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return JSONResponseHandler.error_response("Login failed", 500)

@router.post("/register")
async def register(req: RegisterRequest):
    """Improved register endpoint with guaranteed JSON response"""
    try:
        logger.info(f"Registration attempt for email: {req.email}")
        
        # Validate input
        if not req.name or not req.email or not req.password:
            return JSONResponseHandler.error_response("All fields are required", 400)
        
        if len(req.password) < 6:
            return JSONResponseHandler.error_response("Password must be at least 6 characters", 400)
        
        # Your registration logic here...
        # For example:
        # existing_user = get_user_by_email(req.email)
        # if existing_user:
        #     return JSONResponseHandler.error_response("Email already registered", 400)
        
        # Mock successful response
        response_data = {
            "access_token": "mock_token",
            "token_type": "bearer",
            "user": {
                "id": 2,
                "name": req.name,
                "email": req.email,
                "role": "user"
            }
        }
        
        logger.info(f"Registration successful for: {req.email}")
        return JSONResponseHandler.success_response(response_data, 201)
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return JSONResponseHandler.error_response("Registration failed", 500)

@router.get("/me")
async def get_current_user():
    """Get current user with guaranteed JSON response"""
    try:
        # Your user logic here...
        response_data = {
            "id": 1,
            "name": "Admin",
            "email": "admin@example.com",
            "role": "admin",
            "credits": 999999.0
        }
        
        return JSONResponseHandler.success_response(response_data, 200)
        
    except Exception as e:
        logger.error(f"Get user error: {str(e)}")
        return JSONResponseHandler.error_response("Failed to get user", 500)

# Global exception handler
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all uncaught exceptions and return JSON response"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponseHandler.error_response("Internal server error", 500)

# Example FastAPI app setup
def create_app():
    app = FastAPI(
        title="Dog-Cat API Platform",
        description="Improved API with guaranteed JSON responses"
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Add logging middleware
    app.middleware("http")(log_requests)
    
    # Add exception handler
    app.add_exception_handler(Exception, global_exception_handler)
    
    # Include routers
    app.include_router(router)
    
    # Health check endpoint
    @app.get("/health")
    async def health():
        return JSONResponseHandler.success_response({"status": "healthy"}, 200)
    
    @app.get("/")
    async def root():
        return JSONResponseHandler.success_response({
            "name": "Dog-Cat Classifier API Platform",
            "version": "1.0.0",
            "status": "running"
        }, 200)
    
    return app

# Key improvements made:
# 1. JSONResponseHandler ensures all responses are valid JSON
# 2. Comprehensive error handling with proper status codes
# 3. Request/response logging for debugging
# 4. Input validation with meaningful error messages
# 5. Global exception handler to prevent crashes
# 6. CORS support for frontend integration
# 7. Consistent response format across all endpoints
