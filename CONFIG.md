"""
Configuration and Security Settings for the Authentication System

This file contains detailed explanations of all configurable settings
and security best practices.
"""

# ============================================================================
# JWT & TOKEN SETTINGS
# ============================================================================

# Secret key for signing JWT tokens
# CRITICAL: Change this to a secure random string in production!
# Generate with: python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY = "your-secret-key-change-this-in-production"

# JWT Algorithm (HS256, HS512, RS256, etc.)
ALGORITHM = "HS256"

# Token expiration time in minutes
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ============================================================================
# DATABASE SETTINGS
# ============================================================================

# SQLite (development - default)
# SQLALCHEMY_DATABASE_URL = "sqlite:///./userauth.db"

# PostgreSQL (production recommended)
# SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost:5432/userauth"

# MySQL
# SQLALCHEMY_DATABASE_URL = "mysql://user:password@localhost:3306/userauth"

# ============================================================================
# PASSWORD SECURITY SETTINGS
# ============================================================================

# Password hashing algorithm
# bcrypt: Industry standard, recommended
HASHING_ALGORITHM = "bcrypt"

# bcrypt cost factor (higher = more secure but slower)
# Recommended: 12 (default in passlib)
BCRYPT_ROUNDS = 12

# ============================================================================
# CORS (Cross-Origin Resource Sharing)
# ============================================================================

# Allowed origins for CORS
# In production, specify only trusted domains
CORS_ORIGINS = [
    "http://localhost:3000",      # React dev server
    "http://localhost:8000",      # API
    "http://localhost:8001",      # Docs
    # "https://yourdomain.com",   # Production domain
]

# Allow credentials (cookies, auth headers)
CORS_CREDENTIALS = True

# Allowed HTTP methods
CORS_METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"]

# Allowed headers
CORS_HEADERS = ["*"]

# ============================================================================
# SECURITY HEADERS
# ============================================================================

# These should be added in production for better security
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
}

# ============================================================================
# RATE LIMITING
# ============================================================================

# Rate limit settings (optional - requires slowapi package)
RATE_LIMIT_ENABLED = True

# Login endpoint rate limit (requests per time window)
LOGIN_RATE_LIMIT = "5 per minute"

# Register endpoint rate limit
REGISTER_RATE_LIMIT = "3 per hour"

# General API rate limit
GENERAL_RATE_LIMIT = "100 per minute"

# ============================================================================
# USER & ACCOUNT SETTINGS
# ============================================================================

# Minimum password length
MIN_PASSWORD_LENGTH = 8

# Require password complexity (uppercase, lowercase, numbers, symbols)
REQUIRE_PASSWORD_COMPLEXITY = True

# Account lockout after N failed login attempts
MAX_LOGIN_ATTEMPTS = 5

# Account lockout duration (minutes)
LOCKOUT_DURATION = 15

# Email verification required for registration
EMAIL_VERIFICATION_REQUIRED = False

# Email verification expiration (hours)
EMAIL_VERIFICATION_EXPIRY_HOURS = 24

# Maximum account inactivity before deactivation (days, 0 = disabled)
INACTIVITY_DEACTIVATION_DAYS = 0

# ============================================================================
# SESSION SETTINGS
# ============================================================================

# Refresh token expiration (days)
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Allow concurrent sessions per user
ALLOW_CONCURRENT_SESSIONS = True

# Maximum concurrent sessions per user (0 = unlimited)
MAX_CONCURRENT_SESSIONS = 5

# ============================================================================
# EMAIL SETTINGS (for email verification, password reset)
# ============================================================================

# Email service provider
EMAIL_PROVIDER = "smtp"  # or "sendgrid", "mailgun", etc.

# SMTP settings
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "your-email@gmail.com"
SMTP_PASSWORD = "your-app-password"
SMTP_FROM = "noreply@yourdomain.com"

# SendGrid API key
SENDGRID_API_KEY = ""

# Mailgun API key
MAILGUN_API_KEY = ""

# ============================================================================
# LOGGING & MONITORING
# ============================================================================

# Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL = "INFO"

# Log file location
LOG_FILE = "logs/app.log"

# Maximum log file size (MB)
MAX_LOG_SIZE = 10

# Number of backup log files to keep
BACKUP_COUNT = 5

# Enable audit logging (logs all authentication events)
AUDIT_LOGGING_ENABLED = True

# ============================================================================
# ENVIRONMENT-SPECIFIC SETTINGS
# ============================================================================

# Environment (development, staging, production)
ENVIRONMENT = "development"

# Debug mode (NEVER True in production!)
DEBUG = True

# Enable HTTPS only in production
HTTPS_ONLY = False

# ============================================================================
# TWO-FACTOR AUTHENTICATION (Optional Extension)
# ============================================================================

# Enable 2FA
TWO_FACTOR_ENABLED = False

# 2FA method (email, sms, totp)
TWO_FACTOR_METHOD = "totp"

# TOTP window (number of time steps allowed)
TOTP_WINDOW = 1

# ============================================================================
# SECURITY BEST PRACTICES CHECKLIST
# ============================================================================

"""
Production Deployment Checklist:

[ ] Change SECRET_KEY to a secure random string
[ ] Use HTTPS only (HTTPS_ONLY = True)
[ ] Set DEBUG = False
[ ] Use PostgreSQL or MySQL instead of SQLite
[ ] Configure proper CORS_ORIGINS (not "*")
[ ] Set up email verification
[ ] Enable rate limiting on login endpoint
[ ] Implement password complexity requirements
[ ] Enable audit logging
[ ] Set up HTTPS/SSL certificates
[ ] Use environment variables for secrets
[ ] Enable security headers
[ ] Set up monitoring and alerting
[ ] Use a reverse proxy (nginx, Apache)
[ ] Enable database backups
[ ] Set up log rotation
[ ] Configure WAF (Web Application Firewall)
[ ] Regular security audits
[ ] Keep dependencies updated
[ ] Implement CSRF protection
[ ] Use secure session cookies
[ ] Enable rate limiting on all endpoints
[ ] Set up account lockout after failed attempts
[ ] Implement password reset flow
[ ] Consider OAuth2/OpenID Connect integration
"""

# ============================================================================
# IMPLEMENTATION EXAMPLES
# ============================================================================

"""
Example 1: Production Configuration

import os

SECRET_KEY = os.getenv("SECRET_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "").split(",")
DEBUG = False
ENVIRONMENT = "production"
HTTPS_ONLY = True
EMAIL_VERIFICATION_REQUIRED = True


Example 2: Development Configuration

SECRET_KEY = "dev-secret-key-not-for-production"
DATABASE_URL = "sqlite:///./userauth.db"
CORS_ORIGINS = ["*"]
DEBUG = True
ENVIRONMENT = "development"
HTTPS_ONLY = False


Example 3: Environment-based Configuration

import os

ENV = os.getenv("ENVIRONMENT", "development")

if ENV == "production":
    SECRET_KEY = os.getenv("SECRET_KEY")
    DATABASE_URL = os.getenv("DATABASE_URL")
    CORS_ORIGINS = ["https://yourdomain.com"]
    DEBUG = False
else:
    SECRET_KEY = "dev-key"
    DATABASE_URL = "sqlite:///./userauth.db"
    CORS_ORIGINS = ["*"]
    DEBUG = True
"""

# ============================================================================
# EXTENSION IDEAS
# ============================================================================

"""
1. Password Reset Flow
   - Implement password reset tokens
   - Email-based password reset link
   - Token expiration validation

2. Email Verification
   - Send verification email on registration
   - Verify email before account activation
   - Resend verification email option

3. OAuth2 Integration
   - Google OAuth2
   - GitHub OAuth2
   - Facebook OAuth2

4. Two-Factor Authentication
   - TOTP (Time-based One-Time Password)
   - Email verification code
   - SMS verification code

5. Audit Logging
   - Log all authentication events
   - Track user actions
   - IP address and user-agent logging

6. Account Management
   - User profile updates
   - Change password
   - Delete account
   - View login history

7. Rate Limiting
   - Brute force protection
   - API rate limiting
   - Endpoint-specific limits

8. Advanced Security
   - CSRF protection
   - XSS protection
   - SQL injection prevention
   - Account lockout mechanisms
"""
