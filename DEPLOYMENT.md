# Deployment Guide

## Production Deployment Checklist

Before deploying to production, follow this comprehensive checklist:

### 1. Security Configuration

- [ ] **Change SECRET_KEY** 
  ```python
  # In auth.py
  SECRET_KEY = "your-unique-secure-random-key-minimum-32-chars"
  # Generate: python -c "import secrets; print(secrets.token_urlsafe(32))"
  ```

- [ ] **Update CORS Origins**
  ```python
  # In main.py - only allow your domain
  app.add_middleware(
      CORSMiddleware,
      allow_origins=["https://yourdomain.com"],
      allow_credentials=True,
      allow_methods=["GET", "POST", "DELETE", "PUT", "PATCH"],
      allow_headers=["*"],
  )
  ```

- [ ] **Use PostgreSQL** instead of SQLite
  ```python
  # In database.py
  SQLALCHEMY_DATABASE_URL = "postgresql://user:password@hostname:5432/dbname"
  ```

- [ ] **Enable HTTPS only**
  ```python
  # Add to main.py
  from fastapi.middleware.trustedhost import TrustedHostMiddleware
  
  app.add_middleware(TrustedHostMiddleware, allowed_hosts=["yourdomain.com"])
  ```

### 2. Environment Setup

- [ ] **Use environment variables**
  ```bash
  # Create .env file (DO NOT commit to git!)
  export SECRET_KEY="your-secret"
  export DATABASE_URL="postgresql://..."
  export CORS_ORIGINS="https://yourdomain.com"
  ```

- [ ] **Load environment variables**
  ```python
  # In auth.py or config.py
  import os
  from dotenv import load_dotenv
  
  load_dotenv()
  SECRET_KEY = os.getenv("SECRET_KEY")
  DATABASE_URL = os.getenv("DATABASE_URL")
  ```

- [ ] **Disable debug mode**
  ```python
  # In main.py
  DEBUG = False
  ```

### 3. Database Setup

- [ ] **Create production database**
  ```bash
  # PostgreSQL
  createdb userauth_prod
  psql -U user -d userauth_prod < schema.sql
  ```

- [ ] **Run migrations** (if using Alembic)
  ```bash
  alembic upgrade head
  ```

- [ ] **Test database connection**
  ```bash
  python -c "from userauth.database import engine; print(engine.connect())"
  ```

- [ ] **Set up database backups**
  ```bash
  # Regular automated backups
  pg_dump -U user -d userauth_prod > backup_$(date +%Y%m%d).sql
  ```

### 4. Application Server

- [ ] **Install Gunicorn** (production ASGI server)
  ```bash
  pip install gunicorn
  ```

- [ ] **Create Gunicorn config** (gunicorn_config.py)
  ```python
  bind = "0.0.0.0:8000"
  workers = 4
  worker_class = "uvicorn.workers.UvicornWorker"
  max_requests = 1000
  timeout = 30
  ```

- [ ] **Run with Gunicorn**
  ```bash
  gunicorn userauth.main:app -c gunicorn_config.py
  ```

- [ ] **Use systemd service** (Linux)
  ```ini
  # /etc/systemd/system/userauth.service
  [Unit]
  Description=User Auth Service
  After=network.target
  
  [Service]
  Type=notify
  User=www-data
  WorkingDirectory=/var/www/userauth
  Environment="PATH=/var/www/userauth/venv/bin"
  ExecStart=/var/www/userauth/venv/bin/gunicorn userauth.main:app
  Restart=always
  
  [Install]
  WantedBy=multi-user.target
  ```

### 5. Web Server (Nginx/Apache)

- [ ] **Install Nginx**
  ```bash
  sudo apt-get install nginx
  ```

- [ ] **Nginx configuration**
  ```nginx
  # /etc/nginx/sites-available/userauth
  upstream userauth_api {
      server 127.0.0.1:8000;
  }
  
  server {
      listen 80;
      server_name yourdomain.com www.yourdomain.com;
      return 301 https://$server_name$request_uri;
  }
  
  server {
      listen 443 ssl http2;
      server_name yourdomain.com www.yourdomain.com;
      
      ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
      ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
      
      # Security headers
      add_header Strict-Transport-Security "max-age=31536000" always;
      add_header X-Content-Type-Options "nosniff" always;
      add_header X-Frame-Options "DENY" always;
      add_header X-XSS-Protection "1; mode=block" always;
      
      location / {
          proxy_pass http://userauth_api;
          proxy_set_header Host $host;
          proxy_set_header X-Real-IP $remote_addr;
          proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
          proxy_set_header X-Forwarded-Proto $scheme;
      }
  }
  ```

- [ ] **Enable Nginx site**
  ```bash
  sudo ln -s /etc/nginx/sites-available/userauth /etc/nginx/sites-enabled/
  sudo nginx -t
  sudo systemctl reload nginx
  ```

### 6. SSL/TLS Certificate

- [ ] **Get Let's Encrypt certificate**
  ```bash
  sudo apt-get install certbot python3-certbot-nginx
  sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com
  ```

- [ ] **Auto-renewal**
  ```bash
  sudo systemctl enable certbot.timer
  sudo systemctl start certbot.timer
  ```

### 7. Rate Limiting

- [ ] **Install slowapi**
  ```bash
  pip install slowapi
  ```

- [ ] **Add rate limiting**
  ```python
  from slowapi import Limiter
  from slowapi.util import get_remote_address
  
  limiter = Limiter(key_func=get_remote_address)
  app.state.limiter = limiter
  app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
  
  @app.post("/login")
  @limiter.limit("5/minute")
  def login(request: Request, ...):
      pass
  ```

### 8. Logging & Monitoring

- [ ] **Set up logging**
  ```python
  import logging
  
  logging.basicConfig(
      filename='app.log',
      level=logging.INFO,
      format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
  )
  ```

- [ ] **Install monitoring tools**
  ```bash
  pip install prometheus-client  # For Prometheus monitoring
  ```

- [ ] **Set up error tracking**
  ```bash
  pip install sentry-sdk
  ```

- [ ] **Configure Sentry**
  ```python
  import sentry_sdk
  
  sentry_sdk.init(
      dsn="https://xxx@xxx.ingest.sentry.io/xxx",
      traces_sample_rate=1.0
  )
  ```

### 9. Backup & Disaster Recovery

- [ ] **Database backups**
  ```bash
  # Daily backup script
  #!/bin/bash
  pg_dump -U user -d userauth_prod | gzip > /backup/db_$(date +%Y%m%d).sql.gz
  ```

- [ ] **Cloud backup storage**
  ```bash
  # Upload to S3, Google Cloud, Azure, etc.
  aws s3 cp backup.sql.gz s3://your-bucket/backups/
  ```

- [ ] **Test restore procedure**
  ```bash
  # Regular disaster recovery drills
  ```

### 10. Monitoring & Alerts

- [ ] **Application health checks**
  ```bash
  # Monitor /health endpoint
  curl -f http://localhost:8000/health || systemctl restart userauth
  ```

- [ ] **Set up alerts**
  - Email alerts for errors
  - Uptime monitoring (UptimeRobot, Datadog, etc.)
  - CPU/Memory monitoring
  - Database connection pool monitoring

- [ ] **Log aggregation**
  ```bash
  pip install python-logstash
  # Send logs to ELK stack or CloudWatch
  ```

### 11. Performance Optimization

- [ ] **Enable caching**
  ```python
  from fastapi_cache2 import FastAPICache2
  
  @app.get("/users", tags=["Admin"])
  @cached(namespace="users", expire=3600)
  def list_users(...):
      pass
  ```

- [ ] **Database connection pooling**
  ```python
  # In database.py
  engine = create_engine(
      DATABASE_URL,
      pool_size=10,
      max_overflow=20,
      pool_pre_ping=True
  )
  ```

- [ ] **Gzip compression**
  ```python
  from fastapi.middleware.gzip import GZIPMiddleware
  
  app.add_middleware(GZIPMiddleware, minimum_size=1000)
  ```

### 12. Testing Before Deployment

- [ ] **Run all tests**
  ```bash
  pytest test_auth.py -v
  ```

- [ ] **Load testing**
  ```bash
  pip install locust
  locust -f locustfile.py --host=http://localhost:8000
  ```

- [ ] **Security testing**
  ```bash
  pip install bandit safety
  bandit -r .
  safety check
  ```

- [ ] **Manual testing checklist**
  - [ ] Register new user
  - [ ] Login with correct/incorrect credentials
  - [ ] Access protected routes
  - [ ] Admin functions work
  - [ ] Token expiration works
  - [ ] Database operations function correctly

### 13. Deployment Process

- [ ] **Create deployment script**
  ```bash
  #!/bin/bash
  set -e
  git pull origin main
  source venv/bin/activate
  pip install -r requirements.txt
  pytest
  systemctl restart userauth
  systemctl status userauth
  ```

- [ ] **Use CI/CD pipeline**
  - GitHub Actions, GitLab CI, Jenkins, etc.
  - Automated tests
  - Automated deployment

- [ ] **Version control**
  ```bash
  git tag -a v1.0.0 -m "Production release"
  git push origin v1.0.0
  ```

### 14. Post-Deployment

- [ ] **Verify deployment**
  ```bash
  curl https://yourdomain.com/health
  curl https://yourdomain.com/docs
  ```

- [ ] **Monitor logs**
  ```bash
  tail -f /var/log/userauth/app.log
  systemctl status userauth
  ```

- [ ] **Test all endpoints**
  - Register endpoint
  - Login endpoint
  - Protected routes
  - Admin routes

- [ ] **Create incident response plan**
  - Rollback procedure
  - Emergency contacts
  - Communication plan

### 15. Security Hardening

- [ ] **Firewall configuration**
  ```bash
  # Allow only necessary ports
  ufw allow 22/tcp  # SSH
  ufw allow 80/tcp  # HTTP
  ufw allow 443/tcp # HTTPS
  ```

- [ ] **SSH hardening**
  - Disable password auth
  - Use key-based authentication
  - Change SSH port

- [ ] **Regular security updates**
  ```bash
  sudo apt-get update && sudo apt-get upgrade
  pip install --upgrade pip setuptools wheel
  ```

- [ ] **Dependency vulnerability scanning**
  ```bash
  pip install pip-audit
  pip-audit
  ```

## Deployment Architecture

```
Internet
    ↓
[CloudFlare/CDN - DDoS Protection]
    ↓
[Nginx - Reverse Proxy, SSL Termination]
    ↓
[Gunicorn Workers - 4 workers]
    ↓
[FastAPI Application]
    ↓
[PostgreSQL Database - with Backups]
```

## Monitoring Checklist

- [ ] CPU usage < 70%
- [ ] Memory usage < 80%
- [ ] Database connections healthy
- [ ] API response time < 200ms
- [ ] Error rate < 0.1%
- [ ] 99.9% uptime

## Useful Commands

```bash
# Check application logs
journalctl -u userauth -f

# Monitor system resources
htop

# Check database size
psql -U user -d userauth_prod -c "SELECT pg_size_pretty(pg_database_size('userauth_prod'));"

# Reload Nginx
sudo systemctl reload nginx

# Check SSL certificate expiry
openssl x509 -enddate -noout -in /etc/letsencrypt/live/yourdomain.com/fullchain.pem

# Restart application
sudo systemctl restart userauth

# View system status
sudo systemctl status userauth
```

## Support & Further Reading

- FastAPI Production Guide: https://fastapi.tiangolo.com/deployment/
- Nginx: https://nginx.org/en/docs/
- PostgreSQL: https://www.postgresql.org/docs/
- Let's Encrypt: https://letsencrypt.org/
- Sentry Monitoring: https://sentry.io/
- Security Best Practices: https://owasp.org/

---

**Note:** This guide assumes Linux/Ubuntu server deployment. Adjust commands for your specific OS/environment.
