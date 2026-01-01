from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional

from database import Base, engine, SessionLocal
from models import User
from schemas import (
    UserCreate,
    UserResponse,
    UserLogin,
    Token,
    TokenData
)
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_token,
    SECRET_KEY,
    ALGORITHM,
)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Secure User Authentication API",
    description="A secure user authentication system with JWT tokens and role-based access control",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Database dependency
def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Authentication dependency
async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> TokenData:
    """
    Get the current authenticated user from the JWT token.
    
    Args:
        token: JWT token from the request header
        db: Database session
        
    Returns:
        TokenData with user information
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    credential_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_token(token)
    if payload is None:
        raise credential_exception
    
    username: str = payload.get("sub")
    role: str = payload.get("role")
    
    if username is None:
        raise credential_exception
    
    token_data = TokenData(username=username, role=role)
    
    # Verify user still exists in database
    user = db.query(User).filter(User.username == token_data.username).first()
    if user is None or not user.is_active:
        raise credential_exception
    
    return token_data

# Role-based access control
def require_admin(current_user: TokenData = Depends(get_current_user)):
    """Dependency to require admin role."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

# Routes

@app.get("/", tags=["Root"])
def read_root():
    """Welcome endpoint."""
    return {
        "message": "Welcome to Secure User Authentication API",
        "endpoints": {
            "register": "/register",
            "login": "/login",
            "me": "/me",
            "protected": "/protected",
            "admin": "/admin",
            "users": "/users"
        }
    }

@app.post("/register", response_model=UserResponse, tags=["Authentication"])
def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    Args:
        user: User registration data (username, email, password)
        db: Database session
        
    Returns:
        Created user data
        
    Raises:
        HTTPException: If username or email already exists
    """
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Create new user
    hashed_password = hash_password(user.password)
    new_user = User(
        username=user.username,
        email=user.email,
        password=hashed_password,
        role="user"  # Default role
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user

@app.post("/login", response_model=Token, tags=["Authentication"])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Login with username and password.
    
    Args:
        form_data: Login credentials (username, password)
        db: Database session
        
    Returns:
        JWT access token
        
    Raises:
        HTTPException: If credentials are invalid
    """
    # Find user by username
    user = db.query(User).filter(User.username == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    
    # Create access token
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role}
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/me", response_model=UserResponse, tags=["User"])
def get_current_user_info(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current authenticated user information.
    
    Args:
        current_user: Current user from token
        db: Database session
        
    Returns:
        Current user data
    """
    user = db.query(User).filter(User.username == current_user.username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@app.get("/protected", tags=["Protected"])
def protected_route(current_user: TokenData = Depends(get_current_user)):
    """
    Protected route - requires authentication.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Success message with user information
    """
    return {
        "message": f"Hello {current_user.username}! You are authenticated.",
        "role": current_user.role
    }

@app.get("/admin", tags=["Protected"])
def admin_route(current_user: TokenData = Depends(require_admin)):
    """
    Admin-only route - requires admin role.
    
    Args:
        current_user: Current authenticated user (must be admin)
        
    Returns:
        Admin-only message
    """
    return {
        "message": f"Welcome Admin {current_user.username}!",
        "admin_panel": "You have access to admin features"
    }

@app.get("/users", response_model=list[UserResponse], tags=["Admin"])
def list_users(
    current_user: TokenData = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    List all users (admin only).
    
    Args:
        current_user: Current authenticated user (must be admin)
        db: Database session
        
    Returns:
        List of all users
    """
    users = db.query(User).all()
    return users

@app.patch("/users/{user_id}/role", response_model=UserResponse, tags=["Admin"])
def update_user_role(
    user_id: int,
    new_role: str,
    current_user: TokenData = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Update user role (admin only).
    
    Args:
        user_id: ID of user to update
        new_role: New role to assign (user or admin)
        current_user: Current authenticated user (must be admin)
        db: Database session
        
    Returns:
        Updated user data
        
    Raises:
        HTTPException: If user not found or invalid role
    """
    if new_role not in ["user", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be 'user' or 'admin'"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.role = new_role
    db.commit()
    db.refresh(user)
    
    return user

@app.patch("/users/{user_id}/deactivate", response_model=UserResponse, tags=["Admin"])
def deactivate_user(
    user_id: int,
    current_user: TokenData = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Deactivate a user account (admin only).
    
    Args:
        user_id: ID of user to deactivate
        current_user: Current authenticated user (must be admin)
        db: Database session
        
    Returns:
        Updated user data
        
    Raises:
        HTTPException: If user not found
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_active = False
    db.commit()
    db.refresh(user)
    
    return user

# Health check
@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
