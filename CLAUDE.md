# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a production-ready Flask API gateway that acts as a secure proxy between Claude AI and the KM24 API (Danish business intelligence/data service). The gateway provides rate limiting, authentication token caching, and API key protection.

**Key Purpose:** Allows Claude to securely access KM24 data without exposing credentials or overwhelming the KM24 API.

## Architecture

### Core Components

1. **Token Management** (`get_access_token()`, lines 72-120)
   - Implements smart caching with timestamp-based expiration (23-hour cache)
   - Uses refresh tokens to minimize re-authentication
   - Automatically falls back to full authentication when needed
   - Token cache structure: `{'access_token': str, 'refresh_token': str, 'expires_at': datetime}`

2. **API Security** (`require_api_key` decorator, lines 54-70)
   - Validates `X-API-Key` or `Authorization` header against `GATEWAY_API_KEY`
   - Skips validation if `GATEWAY_API_KEY` is not set (development mode)
   - Logs unauthorized access attempts

3. **Request Proxy** (`km24_request()`, lines 122-158)
   - Central function for all KM24 API communication
   - Handles authentication, headers, and error cases
   - Returns tuple of `(response_data, status_code)`
   - Implements 30-second default timeout

4. **Rate Limiting** (Flask-Limiter, lines 40-45)
   - Global limits: 200 requests/hour, 50 requests/minute
   - Per-endpoint limits vary (50-100/hour depending on endpoint)
   - Uses in-memory storage (`memory://`)

### API Endpoints

- `/health` - Health check (no auth required)
- `/modules` - List all KM24 modules
- `/modules/<id>` - Get specific module details
- `/hits` - Get search results/hits with pagination
- `/companies/search?q=` - Search companies
- `/persons/search?q=` - Search persons
- `/domains/search?q=` - Search domains
- `/user/me` - Get authenticated user info
- `/proxy/<path>` - Generic proxy for any KM24 endpoint (supports GET, POST, PUT, DELETE)

All endpoints except `/health` require API key authentication.

## Development Commands

### Local Development

```bash
# Install dependencies
pip install -r gateway_requirements.txt

# Set up environment (copy .env.example if needed)
# Required variables: KM24_EMAIL, KM24_PASSWORD, GATEWAY_API_KEY

# Run with Flask dev server (development only)
python km24_gateway_improved.py

# Run with Gunicorn (production-like)
gunicorn -w 4 -b 0.0.0.0:5001 --timeout 60 km24_gateway_improved:app
```

### Testing

```bash
# Test health endpoint (no auth)
curl http://localhost:5001/health

# Test with API key
curl -H "X-API-Key: YOUR_KEY" http://localhost:5001/modules

# Test search endpoint
curl -H "X-API-Key: YOUR_KEY" "http://localhost:5001/companies/search?q=transport"
```

### Deployment

```bash
# Deploy to Fly.io
fly launch                                    # First time only
fly secrets set KM24_EMAIL="email@example.com"
fly secrets set KM24_PASSWORD="password"
fly secrets set GATEWAY_API_KEY="$(openssl rand -base64 32)"
fly deploy

# Monitor deployment
fly logs                                      # View logs
fly status                                    # Check status
fly dashboard                                 # Open web dashboard
```

### Docker

```bash
# Build image
docker build -t km24-gateway .

# Run container (requires env vars)
docker run -p 5001:5001 \
  -e KM24_EMAIL="email@example.com" \
  -e KM24_PASSWORD="password" \
  -e GATEWAY_API_KEY="your_key" \
  km24-gateway
```

## Important Implementation Details

### Token Caching Strategy

The gateway implements a three-tier authentication approach:
1. **Check cache** - If token exists and `expires_at > now`, use it (0 API calls)
2. **Refresh token** - If cache expired but refresh token exists, refresh it (1 API call)
3. **Full re-auth** - Only as last resort (2 API calls: token/pair + actual request)

This reduces KM24 API calls by ~50% compared to naive implementations.

### Error Handling

All KM24 requests go through `km24_request()` which handles:
- `requests.Timeout` → 504 Gateway Timeout
- `requests.RequestException` → 500 Internal Server Error
- Non-JSON responses → Wrapped in `{"result": text}`
- Authentication failures → Re-authentication attempt

### Rate Limiting Behavior

When rate limit is exceeded:
- Returns 429 status code
- Includes `X-RateLimit-*` headers in response
- Error handler at line 396-402 provides JSON error message

### Environment Variables

**Required:**
- `KM24_EMAIL` - KM24 account email
- `KM24_PASSWORD` - KM24 account password

**Optional:**
- `KM24_BASE_URL` - Default: `https://km24.dk/api`
- `GATEWAY_API_KEY` - If not set, gateway runs in unprotected development mode

## Security Notes

1. **Never commit `.env` file** - Contains credentials
2. **Generate strong API keys** - Use `openssl rand -base64 32`
3. **Rotate API keys** if compromised - Update `GATEWAY_API_KEY` and redeploy
4. **Monitor logs** for unauthorized access attempts (logged by `require_api_key`)
5. **Rate limits** protect against accidental abuse - adjust if needed in lines 40-44

## File Structure

```
km24_gateway/
├── km24_gateway_improved.py    # Main application (426 lines)
├── gateway_requirements.txt     # Python dependencies
├── Dockerfile                   # Docker image definition
├── fly.toml                     # Fly.io configuration
├── .env                         # Environment variables (gitignored)
├── DEPLOYMENT_GUIDE.md          # Step-by-step deployment instructions
└── GATEWAY_COMPARISON.md        # Comparison with original version
```

## Common Modifications

### Adjusting Rate Limits

Edit lines 40-44 in `km24_gateway_improved.py`:
```python
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["500 per hour", "100 per minute"],  # Increased limits
    storage_uri="memory://"
)
```

### Adjusting Timeout

Edit line 122:
```python
def km24_request(method, endpoint, params=None, json_data=None, timeout=60):  # Increased to 60s
```

### Adding New Endpoints

Follow the pattern at lines 318-393. Example:
```python
@app.route('/your-endpoint', methods=['GET'])
@require_api_key
@limiter.limit("100 per hour")
def your_handler():
    """Your endpoint description"""
    return km24_request("GET", "/km24-api-path")
```

## Deployment Environments

- **Development**: Run with `python km24_gateway_improved.py` (single-threaded, debug output)
- **Production**: Use Gunicorn with 4 workers or deploy to Fly.io (see DEPLOYMENT_GUIDE.md)
- **Fly.io config**: App runs in Stockholm region (arn), 1GB RAM, auto-scaling off
