# KM24 Gateway

🚀 Production-ready Flask gateway for KM24 API with authentication, rate limiting, and caching.

## Overview

This gateway provides a secure, production-ready interface to the KM24 API (Denmark's largest public data database). It handles authentication, token management, rate limiting, and provides a clean REST API.

**Live Gateway:** https://km24-gateway.fly.dev/

## Features

- ✅ Automatic KM24 authentication & token management
- ✅ JWT token caching (23-hour lifetime)
- ✅ Rate limiting protection (200/hour, 50/minute)
- ✅ API key authentication for gateway endpoints
- ✅ Production-ready with Gunicorn
- ✅ Deployed on Fly.io (24/7 uptime)
- ✅ Health checks and monitoring
- ✅ Comprehensive error handling

## Quick Start

### 1. Setup Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your credentials
# KM24_EMAIL=your@email.dk
# KM24_PASSWORD=yourpassword
# GATEWAY_API_KEY=your-secure-key
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Locally

```bash
# Development
python3 km24_gateway_improved.py

# Production
gunicorn -w 4 -b 0.0.0.0:5001 km24_gateway_improved:app
```

### 4. Test

```bash
# Health check (no auth)
curl http://localhost:5001/health

# Get modules (requires API key)
curl -H "X-API-Key: your-key" http://localhost:5001/modules
```

## API Endpoints

### Core Endpoints

| Endpoint | Auth | Method | Description |
|----------|------|--------|-------------|
| `/health` | ❌ | GET | Health check |
| `/` | ❌ | GET | HTML documentation |
| `/modules` | ✅ | GET | List all KM24 modules |
| `/modules/<id>` | ✅ | GET | Get module details with parts |

### Steps (Overvågninger) - CORE FEATURE

**⚠️ Vigtigt:** KM24 er subscription-based. Du opretter "steps" med filtre, og systemet finder hits automatisk.

| Endpoint | Auth | Method | Description |
|----------|------|--------|-------------|
| `/steps/main` | ✅ | POST | Create monitoring step with filters |
| `/steps/main` | ✅ | GET | List all your steps |
| `/steps/main/<step_id>` | ✅ | GET | Get step details |
| `/steps/main/<step_id>` | ✅ | PUT | Update step |
| `/steps/main/<step_id>` | ✅ | DELETE | Delete step |
| `/steps/main/hits/<step_id>` | ✅ | GET | Get hits from specific step |

### Other Endpoints

| Endpoint | Auth | Method | Description |
|----------|------|--------|-------------|
| `/hits` | ✅ | GET | Get hits from ALL steps (no filtering) |
| `/companies/search` | ✅ | GET | Search companies |
| `/persons/search` | ✅ | GET | Search persons |
| `/domains/search` | ✅ | GET | Search domains |
| `/user/me` | ✅ | GET | Get user info |
| `/proxy/<path>` | ✅ | * | Generic proxy |

## Usage Examples

### Step-based Workflow (RECOMMENDED)

KM24 er subscription-based. Her er den korrekte workflow:

```python
import requests

GATEWAY_URL = "https://km24-gateway.fly.dev"
API_KEY = "your-gateway-api-key"

# 1. Get module to see available parts
response = requests.get(
    f"{GATEWAY_URL}/modules/280",  # Udbud
    headers={"X-API-Key": API_KEY}
)
module = response.json()

# 2. Create monitoring step with filters
step_data = {
    "name": "Udbud i Aarhus",
    "moduleId": 280,
    "lookbackDays": 30,
    "parts": [
        {
            "modulePartId": 134,  # Kommune (check module first!)
            "values": ["Aarhus"]
        }
    ]
}

response = requests.post(
    f"{GATEWAY_URL}/steps/main",
    headers={"X-API-Key": API_KEY},
    json=step_data
)
step = response.json()
step_id = step["id"]

# 3. Get hits from your step
response = requests.get(
    f"{GATEWAY_URL}/steps/main/hits/{step_id}",
    headers={"X-API-Key": API_KEY},
    params={"pageSize": 20}
)
hits = response.json()
print(f"Found {hits['count']} hits")
```

### Company Search

```python
# Search companies
response = requests.get(
    f"{GATEWAY_URL}/companies/search",
    headers={"X-API-Key": API_KEY},
    params={"q": "transport"},
    timeout=30
)

if response.status_code == 200:
    data = response.json()
    results = data.get('results', data.get('items', []))
    print(f"Found {len(results)} companies")
```

### cURL Examples

```bash
# Create step
curl -X POST \
  -H "X-API-Key: your-key" \
  -H "Content-Type: application/json" \
  -d '{"name": "Test", "moduleId": 280, "lookbackDays": 30, "parts": []}' \
  https://km24-gateway.fly.dev/steps/main

# Get hits from step
curl -H "X-API-Key: your-key" \
  https://km24-gateway.fly.dev/steps/main/hits/12345

# Search companies
curl -H "X-API-Key: your-key" \
  "https://km24-gateway.fly.dev/companies/search?q=transport"

# Get all modules
curl -H "X-API-Key: your-key" \
  https://km24-gateway.fly.dev/modules
```

## Deployment

### Deploy to Fly.io

```bash
# Login to Fly.io
fly auth login

# Set secrets
fly secrets set KM24_EMAIL="your@email.dk" -a km24-gateway
fly secrets set KM24_PASSWORD="yourpass" -a km24-gateway
fly secrets set GATEWAY_API_KEY="$(openssl rand -base64 32)" -a km24-gateway

# Deploy
fly deploy -a km24-gateway
```

## Project Structure

```
km24_gateway/
├── km24_gateway_improved.py   # Main gateway application
├── Dockerfile                 # Production Docker image
├── fly.toml                   # Fly.io configuration
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (gitignored)
├── .gitignore                 # Git ignore rules
├── README.md                  # This file
├── FIX_GUIDE.md              # Troubleshooting guide
├── DEPLOYMENT_GUIDE.md       # Deployment instructions
├── test_gateway.py           # Test suite
└── correct_usage_example.py  # Usage examples
```

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `KM24_EMAIL` | ✅ | KM24 account email |
| `KM24_PASSWORD` | ✅ | KM24 account password |
| `KM24_BASE_URL` | ❌ | KM24 API URL (default: https://km24.dk/api) |
| `GATEWAY_API_KEY` | ⚠️ | Gateway protection key (required for production) |
| `PORT` | ❌ | Server port (default: 5001) |

### Rate Limits

- **General**: 200 requests/hour, 50 requests/minute
- **Modules**: 100 requests/hour
- **Hits**: 50 requests/hour
- **Search**: 100 requests/hour

## Security

- ✅ All traffic uses HTTPS
- ✅ API key authentication for gateway
- ✅ KM24 credentials stored as environment variables
- ✅ JWT token caching (not stored in code)
- ✅ Rate limiting to prevent abuse
- ✅ Non-root Docker user
- ✅ Secrets management via Fly.io

## Monitoring

### Health Check

```bash
curl https://km24-gateway.fly.dev/health
```

Response:
```json
{
  "status": "ok",
  "service": "KM24 Gateway",
  "version": "2.0",
  "authentication": "valid",
  "protected": true,
  "timestamp": "2025-10-20T20:00:00"
}
```

### Fly.io Monitoring

```bash
# View logs
fly logs -a km24-gateway

# Check status
fly status -a km24-gateway

# View metrics
fly dashboard km24-gateway
```

## Troubleshooting

See [FIX_GUIDE.md](FIX_GUIDE.md) for common issues and solutions.

### Common Issues

**401 Unauthorized**
- Check your `GATEWAY_API_KEY` matches
- Ensure header is exactly `X-API-Key`

**403 Access Denied**
- Missing `X-API-Key` header
- See FIX_GUIDE.md for examples

**Rate Limit (429)**
- Wait 60 seconds before retrying
- Reduce request frequency

## Testing

```bash
# Run test suite
python3 test_gateway.py

# Run usage examples
python3 correct_usage_example.py
```

## License

MIT License - See LICENSE file for details

## Links

- **Live Gateway**: https://km24-gateway.fly.dev/
- **KM24 Website**: https://km24.dk/
- **KM24 API Docs**: https://km24.dk/api/docs/
- **Fly.io**: https://fly.io/

## Support

For issues or questions, see the troubleshooting guide or check the gateway health endpoint.

---

**Status**: ✅ Production Ready | **Uptime**: 24/7 | **Region**: Stockholm (arn)

