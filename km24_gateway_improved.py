#!/usr/bin/env python3
"""
KM24 API Gateway - Production Ready
En sikker gateway mellem Claude og KM24 API med rate limiting og caching
"""

from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from functools import wraps
import requests
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration
KM24_EMAIL = os.environ.get('KM24_EMAIL')
KM24_PASSWORD = os.environ.get('KM24_PASSWORD')
KM24_BASE_URL = os.environ.get('KM24_BASE_URL', 'https://km24.dk/api')
GATEWAY_API_KEY = os.environ.get('GATEWAY_API_KEY')  # VIGTIGT: Sæt dette!

# Validate required variables
if not KM24_EMAIL or not KM24_PASSWORD:
    raise ValueError("KM24_EMAIL og KM24_PASSWORD skal være sat i .env filen")

if not GATEWAY_API_KEY:
    logger.warning("⚠️  GATEWAY_API_KEY ikke sat - gateway er ikke beskyttet!")

# Rate limiting - beskyt mod abuse
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per hour", "50 per minute"],
    storage_uri="memory://"
)

# Token cache med timestamp
TOKEN_CACHE = {
    'access_token': None,
    'refresh_token': None,
    'expires_at': None
}

def require_api_key(f):
    """Decorator til API key validering"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Skip hvis GATEWAY_API_KEY ikke er sat (development mode)
        if not GATEWAY_API_KEY:
            return f(*args, **kwargs)
        
        # Check API key i header
        provided_key = request.headers.get('X-API-Key') or request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if provided_key != GATEWAY_API_KEY:
            logger.warning(f"Unauthorized access attempt from {get_remote_address()}")
            return jsonify({"error": "Unauthorized - Invalid or missing API key"}), 401
        
        return f(*args, **kwargs)
    return decorated_function

def get_access_token():
    """Hent eller forny access token med intelligent caching"""
    global TOKEN_CACHE
    
    # Check om vi har et gyldigt token
    if TOKEN_CACHE['access_token'] and TOKEN_CACHE['expires_at']:
        if datetime.now() < TOKEN_CACHE['expires_at']:
            logger.debug("Using cached access token")
            return TOKEN_CACHE['access_token']
    
    # Prøv at bruge refresh token hvis vi har en
    if TOKEN_CACHE['refresh_token']:
        try:
            response = requests.post(
                f"{KM24_BASE_URL}/token/refresh",
                json={"refresh": TOKEN_CACHE['refresh_token']},
                timeout=10
            )
            if response.status_code == 200:
                tokens = response.json()
                TOKEN_CACHE['access_token'] = tokens['access']
                # Sæt expire tid til 23 timer (tokens lever typisk 24 timer)
                TOKEN_CACHE['expires_at'] = datetime.now() + timedelta(hours=23)
                logger.info("Access token refreshed successfully")
                return TOKEN_CACHE['access_token']
        except Exception as e:
            logger.warning(f"Token refresh failed: {e}")
    
    # Fuld re-authentication
    try:
        response = requests.post(
            f"{KM24_BASE_URL}/token/pair",
            json={"email": KM24_EMAIL, "password": KM24_PASSWORD},
            timeout=10
        )
        
        if response.status_code == 200:
            tokens = response.json()
            TOKEN_CACHE['access_token'] = tokens['access']
            TOKEN_CACHE['refresh_token'] = tokens.get('refresh')
            TOKEN_CACHE['expires_at'] = datetime.now() + timedelta(hours=23)
            logger.info("Full authentication successful")
            return TOKEN_CACHE['access_token']
        else:
            logger.error(f"Authentication failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        return None

def km24_request(method, endpoint, params=None, json_data=None, timeout=30):
    """Lav request til KM24 API med proper error handling"""
    token = get_access_token()
    if not token:
        return {"error": "Could not authenticate with KM24 API"}, 401
    
    headers = {"Authorization": f"Bearer {token}"}
    url = f"{KM24_BASE_URL}{endpoint}"
    
    try:
        logger.info(f"{method} {endpoint}")
        
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            params=params,
            json=json_data,
            timeout=timeout
        )
        
        # Return både data og status code
        try:
            return response.json(), response.status_code
        except ValueError:
            # Response er ikke JSON
            return {"result": response.text}, response.status_code
            
    except requests.Timeout:
        logger.error(f"Timeout on {method} {endpoint}")
        return {"error": "Request timed out"}, 504
    except requests.RequestException as e:
        logger.error(f"Request failed: {e}")
        return {"error": str(e)}, 500
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"error": "Internal server error"}, 500

# API Endpoints

@app.route('/', methods=['GET'])
def index():
    """Velkomstside med API dokumentation"""
    auth_status = "🔒 API Key påkrævet" if GATEWAY_API_KEY else "🔓 Ingen beskyttelse (DEV MODE)"
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>KM24 API Gateway</title>
        <meta charset="utf-8">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; 
                   max-width: 900px; margin: 50px auto; padding: 20px; line-height: 1.6; }}
            h1 {{ color: #2c3e50; }}
            h2 {{ color: #34495e; margin-top: 30px; }}
            .endpoint {{ background: #ecf0f1; padding: 15px; margin: 10px 0; 
                        border-radius: 8px; border-left: 4px solid #3498db; }}
            .method {{ color: #3498db; font-weight: bold; font-family: monospace; }}
            .method.post {{ color: #27ae60; }}
            .method.delete {{ color: #e74c3c; }}
            a {{ color: #3498db; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            .auth-status {{ background: #e8f8f5; padding: 15px; border-radius: 8px; 
                           margin: 20px 0; border-left: 4px solid #1abc9c; }}
            .warning {{ background: #fff3cd; padding: 15px; border-radius: 8px; 
                       margin: 20px 0; border-left: 4px solid #ffc107; }}
            .code {{ background: #2c3e50; color: #ecf0f1; padding: 12px; 
                    border-radius: 6px; font-family: 'Monaco', monospace; 
                    margin: 10px 0; overflow-x: auto; }}
            .stats {{ display: flex; gap: 20px; margin: 20px 0; }}
            .stat {{ background: #3498db; color: white; padding: 15px; 
                    border-radius: 8px; flex: 1; text-align: center; }}
            code {{ background: #ecf0f1; padding: 2px 6px; border-radius: 3px; 
                   font-family: 'Monaco', monospace; }}
        </style>
    </head>
    <body>
        <h1>🚀 KM24 API Gateway</h1>
        <p>Production-ready gateway til KM24 API for Claude AI Skills</p>
        
        <div class="auth-status">
            <strong>🔐 Sikkerhedsstatus:</strong> {auth_status}
            {('<p>Alle beskyttede endpoints kræver <code>X-API-Key</code> header med din gateway nøgle.</p>' +
              '<div class="code">curl -H "X-API-Key: YOUR_GATEWAY_KEY" https://your-gateway.com/modules</div>') 
              if GATEWAY_API_KEY else 
              '<div class="warning"><strong>⚠️ ADVARSEL:</strong> Gateway kører uden API key beskyttelse. Sæt GATEWAY_API_KEY i production!</div>'}
        </div>
        
        <div class="stats">
            <div class="stat">
                <h3>Rate Limit</h3>
                <p>200/time • 50/min</p>
            </div>
            <div class="stat">
                <h3>Timeout</h3>
                <p>30 sekunder</p>
            </div>
            <div class="stat">
                <h3>Status</h3>
                <p>✓ Online</p>
            </div>
        </div>
        
        <h2>📚 Tilgængelige Endpoints</h2>
        
        <div class="endpoint">
            <span class="method">GET</span> <a href="/health">/health</a>
            <p>Health check endpoint - ingen authentication påkrævet</p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> <a href="/modules">/modules</a>
            <p>Hent liste over alle tilgængelige KM24 moduler</p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /modules/&lt;id&gt;
            <p>Hent detaljer om specifikt modul via ID med tilgængelige parts</p>
        </div>
        
        <h2 style="margin-top: 40px;">🔔 Steps (Overvågninger) - CORE FEATURE</h2>
        <p><strong>Vigtigt:</strong> KM24 er subscription-based. Du opretter "steps" (overvågninger) med filtre, 
        og systemet finder automatisk hits over tid.</p>
        
        <div class="endpoint">
            <span class="method post">POST</span> /steps/main
            <p>Opret ny overvågning med filtre</p>
            <p><strong>Body:</strong> <code>{"name": "...", "moduleId": 280, "lookbackDays": 30, "parts": [...]}</code></p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /steps/main
            <p>Hent liste over alle dine steps</p>
            <p><strong>Query params:</strong> <code>moduleId</code> (optional), <code>page</code>, <code>pageSize</code></p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /steps/main/&lt;step_id&gt;
            <p>Hent detaljer om specifik step</p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /steps/main/hits/&lt;step_id&gt;
            <p>Hent hits fra en specifik step</p>
            <p><strong>Query params:</strong> <code>page</code>, <code>pageSize</code>, <code>ordering</code></p>
        </div>
        
        <div class="endpoint">
            <span class="method post">PUT</span> /steps/main/&lt;step_id&gt;
            <p>Opdater eksisterende step</p>
        </div>
        
        <div class="endpoint">
            <span class="method delete">DELETE</span> /steps/main/&lt;step_id&gt;
            <p>Slet step</p>
        </div>
        
        <h2 style="margin-top: 40px;">📊 Hits & Search</h2>
        
        <div class="endpoint">
            <span class="method">GET</span> /hits
            <p>Hent hits fra ALLE dine steps (ingen filtrering mulig)</p>
            <p><strong>Query params:</strong> <code>page</code>, <code>pageSize</code>, <code>ordering</code></p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /companies/search?q=
            <p>Søg efter virksomheder</p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /persons/search?q=
            <p>Søg efter personer</p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /domains/search?q=
            <p>Søg efter domæner</p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> /user/me
            <p>Hent information om den authenticerede bruger</p>
        </div>
        
        <div class="endpoint">
            <span class="method">*</span> /proxy/&lt;endpoint&gt;
            <p>Generic proxy til enhver KM24 API endpoint</p>
            <p><strong>Methods:</strong> GET, POST, PUT, DELETE</p>
        </div>
        
        <h2>💡 Eksempel: Step-baseret Workflow</h2>
        
        <p>KM24 er subscription-based. Her er den korrekte workflow:</p>
        <div class="code">
# 1. Hent modul for at se tilgængelige parts<br>
curl -H "X-API-Key: $KEY" \\<br>
&nbsp;&nbsp;https://your-gateway.com/modules/280<br>
<br>
# 2. Opret step med filtre<br>
curl -X POST \\<br>
&nbsp;&nbsp;-H "X-API-Key: $KEY" \\<br>
&nbsp;&nbsp;-H "Content-Type: application/json" \\<br>
&nbsp;&nbsp;-d '{{"name": "Udbud i Aarhus", "moduleId": 280, \\<br>
&nbsp;&nbsp;&nbsp;&nbsp;"lookbackDays": 30, "parts": [{{"modulePartId": 134, \\<br>
&nbsp;&nbsp;&nbsp;&nbsp;"values": ["Aarhus"]}}]}}' \\<br>
&nbsp;&nbsp;https://your-gateway.com/steps/main<br>
<br>
# 3. Hent hits fra dit step (step_id fra response)<br>
curl -H "X-API-Key: $KEY" \\<br>
&nbsp;&nbsp;https://your-gateway.com/steps/main/hits/12345
        </div>
        
        <h2>📖 Documentation</h2>
        <p>
            <a href="https://km24.dk/api/docs" target="_blank">KM24 API Documentation</a> •
            <a href="https://github.com/your-repo" target="_blank">Gateway GitHub</a>
        </p>
    </body>
    </html>
    """

@app.route('/health', methods=['GET'])
def health():
    """Health check - ingen authentication påkrævet"""
    token_status = "valid" if TOKEN_CACHE['access_token'] else "no_token"
    
    return jsonify({
        "status": "ok",
        "service": "KM24 Gateway",
        "version": "2.0",
        "timestamp": datetime.now().isoformat(),
        "authentication": token_status,
        "protected": bool(GATEWAY_API_KEY)
    })

@app.route('/modules', methods=['GET'])
@require_api_key
@limiter.limit("100 per hour")
def get_modules():
    """Hent alle moduler"""
    return km24_request("GET", "/modules/basic")

@app.route('/modules/<int:module_id>', methods=['GET'])
@require_api_key
@limiter.limit("100 per hour")
def get_module_details(module_id):
    """Hent detaljer om specifikt modul"""
    return km24_request("GET", f"/modules/basic/{module_id}")

@app.route('/hits', methods=['GET'])
@require_api_key
@limiter.limit("50 per hour")
def get_hits():
    """Hent hits/resultater fra ALLE dine steps - ingen filtrering mulig her"""
    params = {
        'page': request.args.get('page', 1),
        'pageSize': request.args.get('pageSize', request.args.get('page_size', 50)),
        'ordering': request.args.get('ordering', '-hitDatetime')
    }
    params = {k: v for k, v in params.items() if v is not None}
    return km24_request("GET", "/hits", params=params)

@app.route('/steps/main', methods=['GET', 'POST'])
@require_api_key
@limiter.limit("100 per hour")
def steps_main():
    """Hent alle steps eller opret nyt step"""
    if request.method == 'GET':
        params = {
            'moduleId': request.args.get('moduleId'),
            'page': request.args.get('page', 1),
            'pageSize': request.args.get('pageSize', 25)
        }
        params = {k: v for k, v in params.items() if v is not None}
        return km24_request("GET", "/steps/main", params=params)
    
    elif request.method == 'POST':
        json_data = request.get_json()
        if not json_data:
            return jsonify({"error": "Request body required"}), 400
        return km24_request("POST", "/steps/main", json_data=json_data)

@app.route('/steps/main/<int:step_id>', methods=['GET', 'PUT', 'DELETE'])
@require_api_key
@limiter.limit("100 per hour")
def steps_detail(step_id):
    """Hent, opdater eller slet specifik step"""
    if request.method == 'GET':
        return km24_request("GET", f"/steps/main/{step_id}")
    
    elif request.method == 'PUT':
        json_data = request.get_json()
        if not json_data:
            return jsonify({"error": "Request body required"}), 400
        return km24_request("PUT", f"/steps/main/{step_id}", json_data=json_data)
    
    elif request.method == 'DELETE':
        return km24_request("DELETE", f"/steps/main/{step_id}")

@app.route('/steps/main/hits/<int:step_id>', methods=['GET'])
@require_api_key
@limiter.limit("50 per hour")
def steps_hits(step_id):
    """Hent hits fra specifik step"""
    params = {
        'page': request.args.get('page', 1),
        'pageSize': request.args.get('pageSize', 25),
        'ordering': request.args.get('ordering', '-hitDatetime')
    }
    params = {k: v for k, v in params.items() if v is not None}
    return km24_request("GET", f"/steps/main/hits/{step_id}", params=params)

@app.route('/companies/search', methods=['GET'])
@require_api_key
@limiter.limit("100 per hour")
def search_companies():
    """Søg virksomheder"""
    query = request.args.get('q', '')
    if not query:
        return jsonify({"error": "Query parameter 'q' is required"}), 400
    return km24_request("GET", "/companies/add/search", params={'q': query})

@app.route('/persons/search', methods=['GET'])
@require_api_key
@limiter.limit("100 per hour")
def search_persons():
    """Søg personer"""
    query = request.args.get('q', '')
    if not query:
        return jsonify({"error": "Query parameter 'q' is required"}), 400
    return km24_request("GET", "/persons/search", params={'q': query})

@app.route('/domains/search', methods=['GET'])
@require_api_key
@limiter.limit("100 per hour")
def search_domains():
    """Søg domæner"""
    query = request.args.get('q', '')
    if not query:
        return jsonify({"error": "Query parameter 'q' is required"}), 400
    return km24_request("GET", "/domains/search", params={'q': query})

@app.route('/user/me', methods=['GET'])
@require_api_key
@limiter.limit("50 per hour")
def get_user_info():
    """Hent bruger information"""
    return km24_request("GET", "/users/me")

@app.route('/proxy/<path:endpoint>', methods=['GET', 'POST', 'PUT', 'DELETE'])
@require_api_key
@limiter.limit("50 per hour")
def proxy(endpoint):
    """Generic proxy endpoint for alle KM24 API calls"""
    return km24_request(
        request.method,
        f"/{endpoint}",
        params=request.args,
        json_data=request.get_json()
    )

# Error handlers
@app.errorhandler(429)
def ratelimit_handler(e):
    """Rate limit exceeded"""
    return jsonify({
        "error": "Rate limit exceeded",
        "message": str(e.description)
    }), 429

@app.errorhandler(500)
def internal_error(e):
    """Internal server error"""
    logger.error(f"Internal error: {e}")
    return jsonify({
        "error": "Internal server error",
        "message": "An unexpected error occurred"
    }), 500

if __name__ == '__main__':
    print("=" * 70)
    print("🚀 KM24 API GATEWAY - Production Ready")
    print("=" * 70)
    print(f"📧 KM24 Email: {KM24_EMAIL}")
    print(f"🔒 Gateway protected: {bool(GATEWAY_API_KEY)}")
    print(f"🌐 Starting server on http://0.0.0.0:5001")
    print("\n⚠️  For production, use Gunicorn:")
    print("   gunicorn -w 4 -b 0.0.0.0:5001 km24_gateway_improved:app")
    print("=" * 70)
    
    # Use Werkzeug's threaded server for better concurrency
    app.run(host='0.0.0.0', port=5001, threaded=True)
