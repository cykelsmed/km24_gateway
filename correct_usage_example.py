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

def create_step(name, module_id, parts, lookback_days=30):
    """
    Opret overvågning (step) - REQUIRES API key
    
    KM24 er subscription-based! Du opretter steps med filtre, 
    og systemet finder automatisk hits over tid.
    
    Args:
        name: Dit navn på overvågningen
        module_id: Modul ID (fx 280 for Udbud)
        parts: Liste af filtre [{"modulePartId": 134, "values": ["Aarhus"]}]
        lookback_days: Hvor mange dage tilbage? (1-90)
    
    Returns:
        dict with 'success' and 'data' or 'error'
    """
    step_data = {
        "name": name,
        "moduleId": module_id,
        "lookbackDays": lookback_days,
        "onlyActive": False,
        "onlySubscribed": False,
        "parts": parts
    }
    
    try:
        response = requests.post(
            f"{GATEWAY_URL}/steps/main",
            headers={"X-API-Key": API_KEY},
            json=step_data,
            timeout=30
        )
        
        if response.status_code in (200, 201):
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
                "error": f"HTTP {response.status_code}: {response.text}"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def list_steps(module_id=None, page=1, page_size=25):
    """
    Hent liste over alle dine steps - REQUIRES API key
    
    Args:
        module_id: Optional - filtrer til specifikt modul
        page: Side nummer
        page_size: Antal per side
    
    Returns:
        dict with 'success' and 'data' or 'error'
    """
    params = {"page": page, "pageSize": page_size}
    if module_id:
        params["moduleId"] = module_id
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/steps/main",
            headers={"X-API-Key": API_KEY},
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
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

def get_step_hits(step_id, page=1, page_size=25):
    """
    Hent hits fra specifik step - REQUIRES API key
    
    Args:
        step_id: Step ID (fra create_step response)
        page: Side nummer
        page_size: Antal hits per side
    
    Returns:
        dict with 'success' and 'data' or 'error'
    """
    params = {
        "page": page,
        "pageSize": page_size,
        "ordering": "-hitDatetime"  # Nyeste først
    }
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/steps/main/hits/{step_id}",
            headers={"X-API-Key": API_KEY},
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
            }
        elif response.status_code == 404:
            return {
                "success": False,
                "error": "Step not found"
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

def delete_step(step_id):
    """
    Slet step - REQUIRES API key
    
    Args:
        step_id: Step ID der skal slettes
    
    Returns:
        dict with 'success' and 'data' or 'error'
    """
    try:
        response = requests.delete(
            f"{GATEWAY_URL}/steps/main/{step_id}",
            headers={"X-API-Key": API_KEY},
            timeout=30
        )
        
        if response.status_code in (200, 204):
            return {
                "success": True,
                "data": {"message": "Step deleted"}
            }
        elif response.status_code == 404:
            return {
                "success": False,
                "error": "Step not found"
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

def get_all_hits(page=1, page_size=50):
    """
    Hent hits fra ALLE dine steps - REQUIRES API key
    
    VIGTIGT: Dette henter hits fra alle steps - ingen filtrering mulig!
    Hvis du vil filtrere, skal du oprette et specifikt step og bruge get_step_hits().
    
    Args:
        page: Side nummer
        page_size: Antal hits per side
    
    Returns:
        dict with 'success' and 'data' or 'error'
    """
    params = {
        "page": page,
        "pageSize": page_size,
        "ordering": "-hitDatetime"
    }
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/hits",
            headers={"X-API-Key": API_KEY},
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            return {
                "success": True,
                "data": response.json()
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

def example_step_workflow():
    """
    KORREKT KM24 WORKFLOW - Step-baseret overvågning
    
    Dette eksempel viser den rigtige måde at bruge KM24 på:
    1. Opret step med filtre
    2. Hent hits fra step'et
    """
    
    print("=" * 70)
    print("🔔 EXAMPLE: Step-baseret Overvågning (Korrekt Workflow)")
    print("=" * 70)
    
    # Step 1: Check gateway is online
    print("\n1️⃣ Checking gateway health...")
    if not check_gateway_health():
        print("❌ Gateway not available. Stopping.")
        return
    
    # Step 2: Hent modul for at se parts
    print("\n2️⃣ Getting module info (Udbud - ID: 280)...")
    module_result = get_modules()
    if not module_result["success"]:
        print(f"❌ Failed: {module_result['error']}")
        return
    
    # Step 3: Opret step med filtre
    print("\n3️⃣ Creating monitoring step...")
    step_result = create_step(
        name="Test: Udbud i Aarhus",
        module_id=280,  # Udbud
        parts=[
            {
                "modulePartId": 134,  # Kommune (check modul først!)
                "values": ["Aarhus"]
            }
        ],
        lookback_days=30
    )
    
    if not step_result["success"]:
        print(f"❌ Step creation failed: {step_result['error']}")
        return
    
    step = step_result["data"]
    step_id = step.get("id")
    print(f"✅ Step created with ID: {step_id}")
    print(f"   Name: {step.get('name')}")
    
    # Step 4: Hent hits fra step
    print(f"\n4️⃣ Fetching hits from step {step_id}...")
    hits_result = get_step_hits(step_id, page_size=10)
    
    if not hits_result["success"]:
        print(f"❌ Failed to get hits: {hits_result['error']}")
    else:
        data = hits_result["data"]
        count = data.get("count", 0)
        items = data.get("items", [])
        
        print(f"✅ Found {count} total hits")
        
        if items:
            print(f"\nFirst {len(items)} hits:")
            for i, hit in enumerate(items, 1):
                title = hit.get("title", "N/A")
                date = hit.get("hitDatetime", "N/A")
                print(f"{i}. {title}")
                print(f"   Date: {date}\n")
        else:
            print("   (No hits yet - step will find hits over time)")
    
    # Step 5: Cleanup - slet test step
    print(f"\n5️⃣ Cleaning up test step...")
    delete_result = delete_step(step_id)
    if delete_result["success"]:
        print(f"✅ Test step deleted")
    else:
        print(f"⚠️ Could not delete step: {delete_result['error']}")

def example_workflow():
    """Legacy example - company search"""
    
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
    items = data.get("results", data.get("items", []))
    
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
    
    # Run step-based workflow (RECOMMENDED)
    print("\n" + "=" * 70 + "\n")
    example_step_workflow()
    
    # Optional: Run legacy company search example
    print("\n" + "=" * 70 + "\n")
    example_workflow()

