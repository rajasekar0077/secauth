# Quick Start Guide

## Installation & Setup

### 1. Create Virtual Environment
```bash
python -m venv .venv
```

### 2. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
.venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
uvicorn userauth.main:app --reload
```

The API will be available at: **http://localhost:8000**

## Quick Test

### Register a New User (in another terminal)
```bash
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123"
  }'
```

### Login
```bash
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=TestPass123"
```

Copy the `access_token` from the response.

### Access Protected Route
```bash
curl -X GET "http://localhost:8000/protected" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## API Documentation

Once the server is running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## File Structure

- `main.py` - FastAPI application with all routes
- `models.py` - SQLAlchemy User model
- `schemas.py` - Pydantic request/response models
- `auth.py` - Authentication utilities (password hashing, JWT)
- `database.py` - Database configuration
- `test_auth.py` - Pytest test suite

## Key Features

✅ User Registration & Login with JWT tokens
✅ Secure password hashing with bcrypt
✅ Role-based access control (user/admin)
✅ Protected routes requiring authentication
✅ Admin-only endpoints
✅ User activation/deactivation
✅ Email validation
✅ Comprehensive error handling
✅ CORS support
✅ Interactive API documentation

## Example Python Client

```python
import requests

BASE_URL = "http://localhost:8000"

# Register
resp = requests.post(f"{BASE_URL}/register", json={
    "username": "alice",
    "email": "alice@example.com",
    "password": "SecurePass123"
})
print(resp.json())

# Login
resp = requests.post(f"{BASE_URL}/login", data={
    "username": "alice",
    "password": "SecurePass123"
})
token = resp.json()["access_token"]
print(f"Token: {token}")

# Access protected route
resp = requests.get(
    f"{BASE_URL}/protected",
    headers={"Authorization": f"Bearer {token}"}
)
print(resp.json())
```

## Running Tests

Install pytest:
```bash
pip install pytest pytest-asyncio httpx
```

Run tests:
```bash
pytest test_auth.py -v
```

## Production Deployment

Before deploying to production:

1. **Change SECRET_KEY** in [auth.py](auth.py#L8)
2. **Set DATABASE_URL** to production database
3. **Update CORS_ORIGINS** to your domain
4. **Use HTTPS** for all connections
5. **Set environment variables** properly
6. **Add rate limiting** to prevent brute force attacks
7. **Implement password strength validation**
8. **Add email verification** for registration
9. **Use refresh tokens** for better security
10. **Enable HTTPS only cookies** for tokens

## Troubleshooting

### Dependencies not installing?
Make sure you're in the virtual environment:
- Windows: `.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

### Port 8000 already in use?
Run on a different port:
```bash
uvicorn userauth.main:app --port 8001
```

### Database errors?
The SQLite database will be created automatically on first run.
For PostgreSQL, ensure the database exists before running.

## Next Steps

1. Read [README.md](README.md) for comprehensive documentation
2. Explore all endpoints via http://localhost:8000/docs
3. Review [test_auth.py](test_auth.py) for usage examples
4. Check [auth.py](auth.py) to customize security settings
