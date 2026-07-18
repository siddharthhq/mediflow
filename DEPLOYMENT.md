# MediFlow Deployment Guide

Production-ready deployment instructions for MediFlow backend.

## Table of Contents
1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [Environment Setup](#environment-setup)
3. [Local Development](#local-development)
4. [Docker Deployment](#docker-deployment)
5. [Server Deployment](#server-deployment)
6. [Monitoring & Logging](#monitoring--logging)
7. [Security Best Practices](#security-best-practices)

---

## Pre-Deployment Checklist

- [ ] Create `.env` file (never commit to Git)
- [ ] Add `ANTHROPIC_API_KEY` environment variable
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Run tests: `python test_mediflow.py`
- [ ] Run examples: `python examples.py`
- [ ] Configure logging level in `.env`
- [ ] Set up monitoring/alerting if applicable
- [ ] Review interaction database (may need updates)
- [ ] Backup any existing production data

---

## Environment Setup

### 1. Prerequisite Software

**Required**:
- Python 3.8+ (tested on 3.8, 3.9, 3.10, 3.11, 3.12)
- pip (Python package manager)
- git (for version control)

**Optional**:
- Docker (for containerized deployment)
- PostgreSQL (for future database integration)

### 2. Get API Key

1. Visit [Anthropic Console](https://console.anthropic.com/account/keys)
2. Create new API key
3. Copy the key (starts with `sk-ant-`)

### 3. Configure Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your API key
# ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

### 4. Verify Installation

```bash
# Test import
python -c "from mediflow import DocumentParser, ConflictDetector; print('✓ Import successful')"

# Run tests
python test_mediflow.py

# Run examples
python examples.py
```

---

## Local Development

### Development Structure

```
mediflow/
├── __init__.py           # Package initialization
├── config.py             # Configuration
├── models.py             # Data models
├── parser.py             # Document parser
├── detector.py           # Conflict detector
├── requirements.txt      # Dependencies
├── .env                  # Environment variables (NOT in Git)
├── .env.example          # Example configuration
├── README.md             # Documentation
├── QUICKSTART.md         # Quick start guide
├── API_REFERENCE.md      # API documentation
├── DEPLOYMENT.md         # This file
├── examples.py           # Usage examples
└── test_mediflow.py      # Unit tests
```

### Development Workflow

```bash
# 1. Create feature branch
git checkout -b feature/my-feature

# 2. Make changes
# Edit mediflow/detector.py, add new interactions, etc.

# 3. Test changes
python test_mediflow.py
python examples.py

# 4. Lint code
python -m py_compile mediflow/*.py

# 5. Commit changes
git add mediflow/
git commit -m "Add new drug interactions"

# 6. Push and create PR
git push origin feature/my-feature
```

### Adding New Interactions

Edit `mediflow/detector.py` DRUG_INTERACTIONS dictionary:

```python
DRUG_INTERACTIONS: Dict[str, List[Dict]] = {
    "new_drug_name": [
        {
            "with": "other_drug",
            "type": "Interaction Type",
            "severity": "high",  # critical, high, moderate, low
            "description": "Clinical description of interaction",
            "recommendation": "Clinical recommendation for prescriber",
        },
    ],
}
```

---

## Docker Deployment

### 1. Create Dockerfile

Save as `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY mediflow/ ./mediflow/
COPY examples.py .
COPY test_mediflow.py .

# Set environment
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "from mediflow import Config; Config.validate()"

# Run with environment from .env
CMD ["python", "-c", "from mediflow import DocumentParser; print('MediFlow Ready')"]
```

### 2. Create .dockerignore

```
.git
.gitignore
.env
.venv
venv
__pycache__
*.pyc
.pytest_cache
.DS_Store
node_modules
*.egg-info
```

### 3. Build and Run

```bash
# Build image
docker build -t mediflow:1.0 .

# Run container
docker run --env-file .env mediflow:1.0

# Run with interactive terminal
docker run -it --env-file .env mediflow:1.0 python examples.py

# Run tests in container
docker run --env-file .env mediflow:1.0 python test_mediflow.py
```

### 4. Docker Compose (Optional)

Save as `docker-compose.yml`:

```yaml
version: '3.8'

services:
  mediflow:
    build: .
    image: mediflow:1.0
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - LOG_LEVEL=${LOG_LEVEL:-INFO}
    volumes:
      - ./prescriptions:/app/prescriptions  # For file uploads
    ports:
      - "8000:8000"  # If adding API server
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "from mediflow import Config; Config.validate()"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Run with:
```bash
docker-compose up -d
docker-compose logs -f
docker-compose down
```

---

## Server Deployment

### Option 1: Linux Virtual Machine

```bash
# 1. SSH into server
ssh user@your-server.com

# 2. Clone repository
git clone https://github.com/yourusername/mediflow.git
cd mediflow

# 3. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Set environment variables
export ANTHROPIC_API_KEY="sk-ant-xxxxx"
export LOG_LEVEL="INFO"

# 6. Test installation
python test_mediflow.py

# 7. Run as background service (using systemd)
```

### Option 2: Heroku Deployment

Create `Procfile`:
```
web: gunicorn app:app
worker: python -m mediflow.api
```

Create `runtime.txt`:
```
python-3.11.5
```

Deploy:
```bash
heroku login
heroku create your-mediflow-app
git push heroku main
heroku config:set ANTHROPIC_API_KEY="sk-ant-xxxxx"
heroku logs --tail
```

### Option 3: AWS Lambda

Create `lambda_handler.py`:
```python
import json
import os
from mediflow import DocumentParser, ConflictDetector, Medicine

def parse_prescription(event, context):
    """Lambda function for document parsing"""
    parser = DocumentParser()
    
    try:
        result = parser.parse_document(event['document_path'])
        return {
            'statusCode': 200,
            'body': json.dumps(result)
        }
    except Exception as e:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': str(e)})
        }

def detect_conflicts(event, context):
    """Lambda function for conflict detection"""
    detector = ConflictDetector()
    
    try:
        medicines = [
            Medicine.from_dict(m) for m in event['medicines']
        ]
        conflicts = detector.detect_conflicts(medicines)
        
        return {
            'statusCode': 200,
            'body': conflicts.to_json()
        }
    except Exception as e:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': str(e)})
        }
```

Deploy with AWS SAM or Serverless Framework.

---

## Monitoring & Logging

### 1. Configure Logging

```python
import logging
from mediflow import DocumentParser, ConflictDetector

# Set logging level
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mediflow.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

try:
    parser = DocumentParser()
    result = parser.parse_document("prescription.jpg")
    logger.info(f"Successfully parsed: {result['medicine_name']}")
except Exception as e:
    logger.error(f"Parse error: {str(e)}", exc_info=True)
```

### 2. Log Files

Store logs in `/var/log/mediflow/`:

```bash
# Create log directory
sudo mkdir -p /var/log/mediflow
sudo chown $USER:$USER /var/log/mediflow

# Configure rotation
cat > /etc/logrotate.d/mediflow << EOF
/var/log/mediflow/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
}
EOF
```

### 3. Metrics to Monitor

- **API Response Time**: Should be <5s per parse
- **Error Rate**: Monitor API errors
- **Interaction Detection Rate**: % of patients with conflicts
- **Risk Score Distribution**: Monitor high-risk patients
- **File Upload Success Rate**: Should be >95%

### 4. Alerting

Set up alerts for:
- API errors or timeouts
- High error rate (>5%)
- Unusual interaction patterns
- API quota usage

---

## Security Best Practices

### 1. API Key Management

```bash
# ✗ DON'T: Hardcode or commit API keys
ANTHROPIC_API_KEY = "sk-ant-xxxxx"  # BAD

# ✓ DO: Use environment variables
import os
api_key = os.getenv("ANTHROPIC_API_KEY")

# ✓ DO: Use secrets manager (AWS Secrets Manager, Azure Key Vault, etc.)
# ✓ DO: Rotate keys regularly (quarterly minimum)
# ✓ DO: Use separate keys for dev/staging/prod
```

### 2. File Upload Security

```python
from pathlib import Path
import os

def secure_validate_upload(file_path: str) -> bool:
    """Validate file upload security"""
    
    # Check file exists
    if not Path(file_path).exists():
        raise FileNotFoundError("File not found")
    
    # Check file size
    max_size = 50 * 1024 * 1024  # 50MB
    if Path(file_path).stat().st_size > max_size:
        raise ValueError("File too large")
    
    # Check file extension (whitelist)
    allowed = {'.pdf', '.jpg', '.jpeg', '.png', '.gif', '.webp'}
    if Path(file_path).suffix.lower() not in allowed:
        raise ValueError("Invalid file type")
    
    # Check file is not symlink (prevent directory traversal)
    if Path(file_path).is_symlink():
        raise ValueError("Symlinks not allowed")
    
    return True
```

### 3. Patient Data Privacy

```python
# Implement HIPAA-compliant practices:
# 1. Encrypt PII at rest
# 2. Use HTTPS for all transfers
# 3. Implement access logging
# 4. Regular security audits
# 5. Secure deletion of data
# 6. Audit trail for all patient access

def anonymize_patient(patient_dict: dict) -> dict:
    """Remove PII for non-essential operations"""
    safe_fields = {'patient_id', 'age', 'gender'}
    return {k: v for k, v in patient_dict.items() if k in safe_fields}
```

### 4. Database Security (Future)

When adding database:
```python
# ✓ Use parameterized queries to prevent SQL injection
# ✓ Encrypt sensitive fields
# ✓ Implement row-level security
# ✓ Use connection pooling
# ✓ Regular backups with encryption
# ✗ Never store plaintext passwords
```

### 5. API Rate Limiting

```python
from functools import wraps
from time import time
import logging

def rate_limit(calls_per_minute: int):
    """Rate limiting decorator"""
    min_interval = 60 / calls_per_minute
    
    def decorator(func):
        func.last_called = 0
        func.min_interval = min_interval
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time() - func.last_called
            if elapsed < func.min_interval:
                raise Exception(f"Rate limit exceeded. Wait {func.min_interval - elapsed:.1f}s")
            
            result = func(*args, **kwargs)
            func.last_called = time()
            return result
        
        return wrapper
    return decorator

# Usage
@rate_limit(calls_per_minute=60)
def parse_document(path: str):
    parser = DocumentParser()
    return parser.parse_document(path)
```

### 6. Input Validation

```python
def validate_medicine_input(data: dict) -> bool:
    """Validate medicine input data"""
    
    required = ['medicine_name', 'dosage', 'frequency', 'doctor', 'date']
    
    # Check required fields
    if not all(field in data for field in required):
        raise ValueError("Missing required fields")
    
    # Check string lengths (prevent DoS)
    for field in required:
        if len(str(data[field])) > 1000:
            raise ValueError(f"Field {field} too long")
    
    # Validate date format
    import re
    if not re.match(r'\d{4}-\d{2}-\d{2}', data['date']):
        raise ValueError("Invalid date format")
    
    return True
```

---

## Health Check Endpoint

Add a simple health check:

```python
def health_check():
    """Verify system is operational"""
    try:
        from mediflow import Config
        Config.validate()
        return {
            "status": "healthy",
            "version": "1.0.0",
            "api": "operational"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

if __name__ == "__main__":
    result = health_check()
    print(result)
```

---

## Rollback Procedure

If deployment fails:

```bash
# 1. Check current status
git log --oneline -5

# 2. Revert to previous version
git revert HEAD
git push

# 3. Redeploy
docker build -t mediflow:1.0 .
docker run --env-file .env mediflow:1.0

# 4. Verify
python test_mediflow.py
```

---

## Performance Optimization

### 1. Caching

```python
from functools import lru_cache

class ConflictDetector:
    @lru_cache(maxsize=1000)
    def _normalize_drug_name(self, name: str) -> str:
        """Cache normalized drug names"""
        # ... normalization logic
        return normalized
```

### 2. Connection Pooling

```python
# For future database connections
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'postgresql://...',
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40
)
```

### 3. Async Processing

```python
import asyncio

async def parse_multiple_documents(paths: list):
    """Parse multiple documents concurrently"""
    parser = DocumentParser()
    tasks = [
        asyncio.to_thread(parser.parse_document, path)
        for path in paths
    ]
    return await asyncio.gather(*tasks)
```

---

## Support & Maintenance

- **Bugs**: Create GitHub issue with reproduction steps
- **Security Issues**: Email security@mediflow.com (do not use GitHub issues)
- **Feature Requests**: Open discussion on GitHub
- **Update Policy**: Monthly minor updates, quarterly major versions

---

**Last Updated**: 2024-01-15
**Version**: 1.0.0
**Maintainer**: MediFlow Team
