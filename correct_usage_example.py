#!/usr/bin/env python3
"""
CORRECT USAGE EXAMPLE - KM24 Gateway
Copy this pattern for your scripts
"""

import requests
import json

# ✅ CORRECT Configuration
GATEWAY_URL = "https://km24-gateway.fly.dev"
API_KEY = "km24_01K81733EHQ206K8G3YGTGAHE1"

def check_gateway_health():
    """
    Health check - NO API key needed
    Returns True if gateway is online
    """
    try:
        response = requests.get(
            f"{GATEWAY_URL}/health",
            timeout=10  # Health check should be fast
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Gateway online: {data['service']} v{data['version']}")
            return True
        else:
            print(f"❌ Gateway returned: {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Gateway timeout - is it running?")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to gateway")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def search_companies(query, timeout=30):
    """
    Search companies - REQUIRES API key
    
    Args:
        query: Search term (e.g., "transport", "Copenhagen")
        timeout: Request timeout in seconds (default: 30)
    
    Returns:
        dict with 'success' and 'data' or 'error'
    """
    try:
        response = requests.get(
            f"{GATEWAY_URL}/companies/search",
            headers={"X-API-Key": API_KEY},  # ⚠️ REQUIRED!
            params={"q": query},
            timeout=timeout
        )
        
        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }
        elif response.status_code == 401:
            return {
                "success": False,
                "error": "Invalid API key - check your GATEWAY_API_KEY"
            }
        elif response.status_code == 400:
            return {
                "success": False,
                "error": "Bad request - query parameter required"
            }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {response.text}"
            }
            
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "Request timeout - KM24 API might be slow"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def get_modules():
    """
    Get all available modules - REQUIRES API key
    
    Returns:
        dict with 'success' and 'data' or 'error'
    """
    try:
        response = requests.get(
            f"{GATEWAY_URL}/modules",
            headers={"X-API-Key": API_KEY},  # ⚠️ REQUIRED!
            timeout=30
        )
        
        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }
        elif response.status_code == 401:
            return {
                "success": False,
                "error": "Invalid API key"
            }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def search_hits(search_term=None, module_id=None, page=1, page_size=50):
    """
    Search KM24 data - REQUIRES API key
    
    Args:
        search_term: Optional search query
        module_id: Optional module ID to filter by
        page: Page number (default: 1)
        page_size: Results per page (default: 50)
    
    Returns:
        dict with 'success' and 'data' or 'error'
    """
    params = {
        "page": page,
        "page_size": page_size
    }
    
    if search_term:
        params["search"] = search_term
    if module_id:
        params["module"] = module_id
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/hits",
            headers={"X-API-Key": API_KEY},  # ⚠️ REQUIRED!
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }
        elif response.status_code == 401:
            return {
                "success": False,
                "error": "Invalid API key"
            }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# ==================== EXAMPLES ====================

def example_workflow():
    """Complete example workflow"""
    
    print("=" * 70)
    print("🍬 EXAMPLE: Search for candy shops in Copenhagen")
    print("=" * 70)
    
    # Step 1: Check gateway is online
    print("\n1️⃣ Checking gateway health...")
    if not check_gateway_health():
        print("❌ Gateway not available. Stopping.")
        return
    
    # Step 2: Search companies
    print("\n2️⃣ Searching for candy shops...")
    result = search_companies("slik København", timeout=60)
    
    if not result["success"]:
        print(f"❌ Search failed: {result['error']}")
        return
    
    # Step 3: Process results
    data = result["data"]
    items = data.get("items", [])
    
    if not items:
        print("No results found")
        return
    
    print(f"✅ Found {len(items)} companies\n")
    
    # Show first 10 results
    for i, company in enumerate(items[:10], 1):
        name = company.get("name", "N/A")
        cvr = company.get("cvr", "N/A")
        city = company.get("city", "N/A")
        
        print(f"{i}. {name}")
        print(f"   CVR: {cvr}")
        print(f"   City: {city}\n")
    
    if len(items) > 10:
        print(f"... and {len(items) - 10} more")

def simple_test():
    """Simple test to verify everything works"""
    
    print("\n🧪 SIMPLE TEST\n")
    
    # Test 1: Health check
    print("Test 1: Health check (no API key)")
    if check_gateway_health():
        print("✅ PASS\n")
    else:
        print("❌ FAIL - Gateway not responding\n")
        return
    
    # Test 2: Get modules
    print("Test 2: Get modules (with API key)")
    result = get_modules()
    
    if result["success"]:
        count = result["data"]["count"]
        print(f"✅ PASS - Found {count} modules\n")
    else:
        print(f"❌ FAIL - {result['error']}\n")

if __name__ == "__main__":
    # Run simple test first
    simple_test()
    
    # Then run full example
    print("\n" + "=" * 70 + "\n")
    example_workflow()

