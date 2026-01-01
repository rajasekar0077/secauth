#!/usr/bin/env python3
"""
API Usage Examples - Comprehensive guide with real-world scenarios

This file contains practical examples for using the authentication API
with various HTTP clients and programming languages.
"""

# ============================================================================
# CURL EXAMPLES
# ============================================================================

"""
# Register a new user
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "email": "alice@example.com",
    "password": "SecurePass123"
  }' | jq .

# Login and get token
RESPONSE=$(curl -s -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice&password=SecurePass123")

TOKEN=$(echo $RESPONSE | jq -r '.access_token')
echo "Token: $TOKEN"

# Get current user info
curl -X GET "http://localhost:8000/me" \
  -H "Authorization: Bearer $TOKEN" | jq .

# Access protected route
curl -X GET "http://localhost:8000/protected" \
  -H "Authorization: Bearer $TOKEN" | jq .

# Try accessing admin route (should fail with 403)
curl -X GET "http://localhost:8000/admin" \
  -H "Authorization: Bearer $TOKEN" | jq .

# Health check
curl http://localhost:8000/health | jq .

# API documentation
curl http://localhost:8000/docs
"""

# ============================================================================
# PYTHON EXAMPLES
# ============================================================================

import requests
import json

BASE_URL = "http://localhost:8000"

def example_basic_flow():
    """Basic registration and login flow."""
    
    # 1. Register new user
    print("1. Registering new user...")
    register_data = {
        "username": "bob",
        "email": "bob@example.com",
        "password": "BobPassword123"
    }
    
    response = requests.post(f"{BASE_URL}/register", json=register_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # 2. Login
    print("\n2. Logging in...")
    login_data = {
        "username": "bob",
        "password": "BobPassword123"
    }
    
    response = requests.post(f"{BASE_URL}/login", data=login_data)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"Token: {token[:50]}...")
        return token
    else:
        print(f"Error: {response.json()}")
        return None

def example_protected_route(token):
    """Access protected route with JWT token."""
    
    print("\n3. Accessing protected route...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/protected", headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def example_admin_route(token):
    """Try accessing admin route."""
    
    print("\n4. Trying to access admin route...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/admin", headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 403:
        print(f"Expected error: {response.json()['detail']}")
    else:
        print(f"Response: {json.dumps(response.json(), indent=2)}")

def example_get_user_info(token):
    """Get current user information."""
    
    print("\n5. Getting current user info...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/me", headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def example_invalid_token():
    """Try accessing with invalid token."""
    
    print("\n6. Trying with invalid token...")
    headers = {"Authorization": "Bearer invalid_token_123"}
    
    response = requests.get(f"{BASE_URL}/protected", headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def example_duplicate_user():
    """Try registering duplicate user."""
    
    print("\n7. Trying to register duplicate user...")
    register_data = {
        "username": "bob",
        "email": "bob2@example.com",
        "password": "AnotherPassword"
    }
    
    response = requests.post(f"{BASE_URL}/register", json=register_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    print("=== Basic API Flow ===")
    token = example_basic_flow()
    
    if token:
        example_protected_route(token)
        example_admin_route(token)
        example_get_user_info(token)
    
    example_invalid_token()
    example_duplicate_user()

# ============================================================================
# JAVASCRIPT/FETCH EXAMPLES
# ============================================================================

"""
// Register
fetch('http://localhost:8000/register', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    username: 'charlie',
    email: 'charlie@example.com',
    password: 'CharliePass123'
  })
})
.then(response => response.json())
.then(data => console.log('Registered:', data));

// Login
fetch('http://localhost:8000/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/x-www-form-urlencoded',
  },
  body: 'username=charlie&password=CharliePass123'
})
.then(response => response.json())
.then(data => {
  const token = data.access_token;
  console.log('Token:', token);
  
  // Access protected route
  fetch('http://localhost:8000/protected', {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  .then(response => response.json())
  .then(data => console.log('Protected:', data));
});
"""

# ============================================================================
# AXIOS EXAMPLES (JAVASCRIPT)
# ============================================================================

"""
import axios from 'axios';

const API_URL = 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_URL
});

// Register
async function register() {
  try {
    const response = await api.post('/register', {
      username: 'david',
      email: 'david@example.com',
      password: 'DavidPass123'
    });
    console.log('User registered:', response.data);
  } catch (error) {
    console.error('Registration error:', error.response.data);
  }
}

// Login
async function login(username, password) {
  try {
    const response = await api.post('/login', 
      `username=${username}&password=${password}`,
      {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
      }
    );
    
    const token = response.data.access_token;
    localStorage.setItem('token', token);
    
    // Set default header
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    
    return token;
  } catch (error) {
    console.error('Login error:', error.response.data);
  }
}

// Get current user
async function getCurrentUser() {
  try {
    const response = await api.get('/me');
    console.log('Current user:', response.data);
    return response.data;
  } catch (error) {
    console.error('Error fetching user:', error.response.data);
  }
}

// Access protected route
async function accessProtected() {
  try {
    const response = await api.get('/protected');
    console.log('Protected data:', response.data);
    return response.data;
  } catch (error) {
    console.error('Access denied:', error.response.data);
  }
}

// Usage
await register();
const token = await login('david', 'DavidPass123');
const user = await getCurrentUser();
const protected = await accessProtected();
"""

# ============================================================================
# REACT EXAMPLE
# ============================================================================

"""
import { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

export default function AuthExample() {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [token, setToken] = useState('');
  const [user, setUser] = useState(null);

  const handleRegister = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post(`${API_URL}/register`, {
        username,
        email,
        password
      });
      alert('User registered successfully!');
      console.log('Registered:', response.data);
    } catch (error) {
      alert('Registration error: ' + error.response.data.detail);
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post(
        `${API_URL}/login`,
        `username=${username}&password=${password}`,
        { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }
      );
      const newToken = response.data.access_token;
      setToken(newToken);
      localStorage.setItem('token', newToken);
      alert('Logged in successfully!');
      
      // Fetch user info
      const userResponse = await axios.get(`${API_URL}/me`, {
        headers: { 'Authorization': `Bearer ${newToken}` }
      });
      setUser(userResponse.data);
    } catch (error) {
      alert('Login error: ' + error.response.data.detail);
    }
  };

  const handleLogout = () => {
    setToken('');
    setUser(null);
    localStorage.removeItem('token');
  };

  return (
    <div>
      {!token ? (
        <div>
          <h2>Register</h2>
          <form onSubmit={handleRegister}>
            <input
              type="text"
              placeholder="Username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
            />
            <input
              type="email"
              placeholder="Email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            <input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
            <button type="submit">Register</button>
          </form>

          <h2>Login</h2>
          <form onSubmit={handleLogin}>
            <input
              type="text"
              placeholder="Username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
            />
            <input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
            <button type="submit">Login</button>
          </form>
        </div>
      ) : (
        <div>
          <h2>Welcome, {user?.username}!</h2>
          <p>Email: {user?.email}</p>
          <p>Role: {user?.role}</p>
          <button onClick={handleLogout}>Logout</button>
        </div>
      )}
    </div>
  );
}
"""

# ============================================================================
# POSTMAN COLLECTION
# ============================================================================

"""
{
  "info": {
    "name": "User Authentication API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Register",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\\n  \\"username\\": \\"testuser\\",\\n  \\"email\\": \\"test@example.com\\",\\n  \\"password\\": \\"TestPass123\\"\\n}"
        },
        "url": {
          "raw": "http://localhost:8000/register",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["register"]
        }
      }
    },
    {
      "name": "Login",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/x-www-form-urlencoded"
          }
        ],
        "body": {
          "mode": "urlencoded",
          "urlencoded": [
            {
              "key": "username",
              "value": "testuser"
            },
            {
              "key": "password",
              "value": "TestPass123"
            }
          ]
        },
        "url": {
          "raw": "http://localhost:8000/login",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["login"]
        }
      }
    },
    {
      "name": "Protected Route",
      "request": {
        "method": "GET",
        "header": [
          {
            "key": "Authorization",
            "value": "Bearer {{token}}"
          }
        ],
        "url": {
          "raw": "http://localhost:8000/protected",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["protected"]
        }
      }
    }
  ]
}
"""

# ============================================================================
# TESTING WITH PYTEST
# ============================================================================

"""
# Run tests
pytest test_auth.py -v

# Run specific test
pytest test_auth.py::TestLogin::test_login_success -v

# Run with coverage
pytest --cov=userauth test_auth.py

# Run with detailed output
pytest test_auth.py -vv -s
"""

# ============================================================================
# ERROR HANDLING
# ============================================================================

"""
Common HTTP Status Codes:

200 OK - Successful request
201 Created - Resource created (registration)
400 Bad Request - Invalid input
{
  "detail": "Username or email already registered"
}

401 Unauthorized - Invalid credentials or expired token
{
  "detail": "Incorrect username or password"
}

403 Forbidden - Insufficient permissions
{
  "detail": "Admin access required"
}

404 Not Found - Resource not found
{
  "detail": "User not found"
}

422 Unprocessable Entity - Validation error
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "invalid email format",
      "type": "value_error.email"
    }
  ]
}
"""

# ============================================================================
# ADVANCED USAGE PATTERNS
# ============================================================================

"""
1. Token Refresh Pattern
   - Store token in localStorage
   - Refresh token before expiration
   - Implement logout with token cleanup

2. Request Interceptors
   - Automatically add Authorization header
   - Handle 401 errors by redirecting to login
   - Retry failed requests

3. Error Handling
   - Catch 401 errors globally
   - Show user-friendly error messages
   - Log errors for debugging

4. User Sessions
   - Store user info in app state
   - Persist session across page reloads
   - Clean up on logout

5. Admin Operations
   - Check user role before showing admin UI
   - Handle 403 errors gracefully
   - Provide fallback UI for non-admin users
"""

# ============================================================================
# USEFUL TOOLS
# ============================================================================

"""
1. Postman - API testing and documentation
   https://www.postman.com/

2. Insomnia - API client alternative
   https://insomnia.rest/

3. Thunder Client - VS Code extension
   https://www.thunderclient.com/

4. HTTP Client - PyCharm/IntelliJ extension
   Built-in to JetBrains IDEs

5. REST Client - VS Code extension
   Creates .http files for testing

6. cURL - Command line tool
   Pre-installed on most systems

7. HTTPie - Modern cURL alternative
   http https://httpie.io/
"""
