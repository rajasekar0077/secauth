# Secure User Authentication System

A comprehensive user authentication system built with FastAPI, featuring secure login/registration, JWT token-based authentication, password hashing, and role-based access control (RBAC).

## Features

✅ **User Registration & Login**
- Secure user registration with email validation
- Login with username/password returning JWT tokens
- Password hashing using bcrypt

✅ **JWT Token Authentication**
- Stateless token-based authentication
- Configurable token expiration (default: 30 minutes)
- Automatic token validation on protected routes

✅ **Role-Based Access Control (RBAC)**
- Two roles: `user` and `admin`
- Admin-only endpoints for user management
- Easy-to-extend role system

✅ **Security Features**
- Password hashing with bcrypt
- JWT token signing with secret key
- CORS support for cross-origin requests
- User account activation/deactivation
- Secure password verification

✅ **Database**
- SQLAlchemy ORM
- SQLite database (easily switchable to PostgreSQL/MySQL)
- User model with timestamps and active status

## Project Structure

```
userauth/
├── __init__.py           # Package initialization
├── main.py              # FastAPI application & routes
├── models.py            # SQLAlchemy User model
├── schemas.py           # Pydantic request/response schemas
├── auth.py              # Authentication utilities (hashing, JWT)
├── database.py          # Database configuration
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Installation

### 1. Create Virtual Environment

```bash
python -m venv .venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### Change Secret Key (IMPORTANT!)

For production, update the `SECRET_KEY` in [auth.py](auth.py#L8):

```python
SECRET_KEY = "your-very-secure-secret-key-min-32-chars"  # Change this!
```

### Database Configuration

To use PostgreSQL instead of SQLite, update [database.py](database.py#L4):

```python
SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost/userauth"
```

## Running the Server

```bash
uvicorn userauth.main:app --reload
```

The API will be available at `http://localhost:8000`

### Interactive API Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## API Endpoints

### Authentication Endpoints

#### Register New User
```
POST /register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword123"
}
```

**Response (201):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00"
}
```

#### Login
```
POST /login
Content-Type: application/x-www-form-urlencoded

username=john_doe&password=securepassword123
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Protected Endpoints

#### Get Current User Info
```
GET /me
Authorization: Bearer {access_token}
```

**Response (200):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00"
}
```

#### Protected Route
```
GET /protected
Authorization: Bearer {access_token}
```

**Response (200):**
```json
{
  "message": "Hello john_doe! You are authenticated.",
  "role": "user"
}
```

### Admin-Only Endpoints

#### Admin Route
```
GET /admin
Authorization: Bearer {admin_token}
```

**Response (200):**
```json
{
  "message": "Welcome Admin john_doe!",
  "admin_panel": "You have access to admin features"
}
```

#### List All Users
```
GET /users
Authorization: Bearer {admin_token}
```

#### Update User Role
```
PATCH /users/{user_id}/role?new_role=admin
Authorization: Bearer {admin_token}
```

#### Deactivate User
```
PATCH /users/{user_id}/deactivate
Authorization: Bearer {admin_token}
```

## Usage Examples

### Using cURL

#### Register
```bash
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "email": "alice@example.com",
    "password": "securepass123"
  }'
```

#### Login
```bash
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice&password=securepass123"
```

#### Access Protected Route
```bash
TOKEN="your_jwt_token_here"
curl -X GET "http://localhost:8000/protected" \
  -H "Authorization: Bearer $TOKEN"
```

### Using Python Requests

```python
import requests

BASE_URL = "http://localhost:8000"

# Register
register_data = {
    "username": "bob",
    "email": "bob@example.com",
    "password": "securepass456"
}
response = requests.post(f"{BASE_URL}/register", json=register_data)
print(response.json())

# Login
login_data = {"username": "bob", "password": "securepass456"}
response = requests.post(f"{BASE_URL}/login", data=login_data)
token = response.json()["access_token"]

# Access protected route
headers = {"Authorization": f"Bearer {token}"}
response = requests.get(f"{BASE_URL}/protected", headers=headers)
print(response.json())
```

## Security Best Practices

1. **Change Secret Key:** Always use a strong, randomly generated secret key in production
2. **Use HTTPS:** Always use HTTPS in production
3. **Environment Variables:** Store sensitive data in environment variables
4. **Token Expiration:** Set appropriate token expiration times
5. **Password Requirements:** Add password strength validation
6. **Rate Limiting:** Implement rate limiting on authentication endpoints
7. **Database Security:** Use strong database passwords and secure connections
8. **CORS:** Restrict CORS origins to trusted domains in production

## Example: Adding Password Validation

Add to [schemas.py](schemas.py):

```python
from pydantic import validator

class UserCreate(UserBase):
    password: str
    
    @validator('password')
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v
```

## Extending the System

### Add Custom Claims to Token

In [auth.py](auth.py), modify `create_access_token`:

```python
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    to_encode.update({"custom_claim": "value"})
    # ... rest of function
```

### Add Email Verification

Add `email_verified` column to User model and implement email verification flow.

### Add Refresh Tokens

Create separate refresh token endpoint for token renewal without re-authentication.

## Error Handling

The API returns standard HTTP status codes:

- `200 OK` - Successful request
- `201 Created` - User created
- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Invalid credentials or expired token
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

## License

MIT License - Feel free to use this project for learning and development.

## Support

For issues or questions, refer to the [FastAPI documentation](https://fastapi.tiangolo.com/) or create an issue in the repository.
