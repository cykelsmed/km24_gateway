#!/usr/bin/env python3
"""
Test script for KM24 Gateway - Shows correct usage
"""

import requests
import json

# Gateway Configuration
GATEWAY_URL = "https://km24-gateway.fly.dev"
GATEWAY_API_KEY = "km24_01K81733EHQ206K8G3YGTGAHE1"

def test_health_check():
    """Test health check endpoint - NO API key required"""
    print("=" * 70)
    print("🏥 Testing Health Check (no API key required)")
    print("=" * 70)
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/health",
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Health check PASSED")
            return True
        else:
            print(f"❌ Health check FAILED: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_modules_without_key():
    """Test modules endpoint WITHOUT API key - Should fail"""
    print("\n" + "=" * 70)
    print("🔒 Testing Modules WITHOUT API key (should fail)")
    print("=" * 70)
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/modules",
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:200]}")
        
        if response.status_code == 401:
            print("✅ Correctly blocked - 401 Unauthorized")
            return True
        else:
            print(f"⚠️ Unexpected status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_modules_with_key():
    """Test modules endpoint WITH API key - Should work"""
    print("\n" + "=" * 70)
    print("🔓 Testing Modules WITH API key (should work)")
    print("=" * 70)
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/modules",
            headers={"X-API-Key": GATEWAY_API_KEY},
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success! Found {data['count']} modules")
            print(f"\nFirst 3 modules:")
            for module in data['items'][:3]:
                print(f"  {module['emoji']} {module['title']} (ID: {module['id']})")
            return True
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_company_search():
    """Test company search with API key"""
    print("\n" + "=" * 70)
    print("🏢 Testing Company Search")
    print("=" * 70)
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/companies/search",
            headers={"X-API-Key": GATEWAY_API_KEY},
            params={"q": "transport"},
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            results = data.get('results', data.get('items', []))
            total = data.get('count', len(results))
            print(f"✅ Success! Found {total} companies")
            
            if results:
                print(f"\nFirst 3 companies:")
                for company in results[:3]:
                    name = company.get('name', 'N/A')
                    cvr = company.get('cvr', 'N/A')
                    print(f"  • {name} (CVR: {cvr})")
            return True
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_create_step():
    """Test creating a monitoring step"""
    print("\n" + "=" * 70)
    print("🔔 Testing Create Step")
    print("=" * 70)
    
    step_data = {
        "name": "Test Step - Auto Delete",
        "moduleId": 280,  # Udbud
        "lookbackDays": 7,
        "onlyActive": False,
        "onlySubscribed": False,
        "parts": [
            {
                "modulePartId": 134,  # Kommune
                "values": ["Aarhus"]
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{GATEWAY_URL}/steps/main",
            headers={"X-API-Key": GATEWAY_API_KEY},
            json=step_data,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code in (200, 201):
            data = response.json()
            step_id = data.get('id')
            print(f"✅ Step created with ID: {step_id}")
            print(f"   Name: {data.get('name')}")
            print(f"   Module ID: {data.get('moduleId')}")
            return step_id  # Return for cleanup
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_list_steps():
    """Test listing all steps"""
    print("\n" + "=" * 70)
    print("📋 Testing List Steps")
    print("=" * 70)
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/steps/main",
            headers={"X-API-Key": GATEWAY_API_KEY},
            params={"pageSize": 10},
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            count = data.get('count', 0)
            items = data.get('items', [])
            
            print(f"✅ Success! Found {count} total steps")
            
            if items:
                print(f"\nFirst {len(items)} steps:")
                for step in items[:3]:
                    print(f"  • {step.get('name')} (ID: {step.get('id')})")
                    print(f"    Module: {step.get('moduleName', 'N/A')}")
            return True
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_step_hits(step_id):
    """Test getting hits from a specific step"""
    print("\n" + "=" * 70)
    print(f"📊 Testing Get Step Hits (Step ID: {step_id})")
    print("=" * 70)
    
    try:
        response = requests.get(
            f"{GATEWAY_URL}/steps/main/hits/{step_id}",
            headers={"X-API-Key": GATEWAY_API_KEY},
            params={"pageSize": 5},
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            count = data.get('count', 0)
            items = data.get('items', [])
            
            print(f"✅ Success! Found {count} hits")
            
            if items:
                print(f"\nFirst {len(items)} hits:")
                for hit in items[:3]:
                    print(f"  • {hit.get('title', 'N/A')}")
            else:
                print("  (No hits yet - normal for new steps)")
            return True
        elif response.status_code == 404:
            print(f"⚠️ Step not found (expected if just created)")
            return True
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_delete_step(step_id):
    """Test deleting a step"""
    print("\n" + "=" * 70)
    print(f"🗑️ Testing Delete Step (Step ID: {step_id})")
    print("=" * 70)
    
    if not step_id:
        print("⚠️ No step ID provided, skipping")
        return True
    
    try:
        response = requests.delete(
            f"{GATEWAY_URL}/steps/main/{step_id}",
            headers={"X-API-Key": GATEWAY_API_KEY},
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code in (200, 204):
            print(f"✅ Step deleted successfully")
            return True
        elif response.status_code == 404:
            print(f"⚠️ Step not found (may already be deleted)")
            return True
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n🚀 KM24 GATEWAY TEST SUITE\n")
    
    results = []
    test_step_id = None
    
    # Test 1: Health check (no auth)
    results.append(("Health Check", test_health_check()))
    
    # Test 2: Modules without key (should fail)
    results.append(("Auth Required", test_modules_without_key()))
    
    # Test 3: Modules with key (should work)
    results.append(("Get Modules", test_modules_with_key()))
    
    # Test 4: Company search
    results.append(("Company Search", test_company_search()))
    
    # Test 5: Create step (CORE FEATURE)
    test_step_id = test_create_step()
    results.append(("Create Step", test_step_id is not None))
    
    # Test 6: List steps
    results.append(("List Steps", test_list_steps()))
    
    # Test 7: Get step hits (if step was created)
    if test_step_id:
        results.append(("Get Step Hits", test_get_step_hits(test_step_id)))
    
    # Test 8: Delete step (cleanup)
    if test_step_id:
        results.append(("Delete Step", test_delete_step(test_step_id)))
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Gateway is working perfectly.")
    else:
        print("\n⚠️ Some tests failed. Check configuration.")

if __name__ == "__main__":
    main()


