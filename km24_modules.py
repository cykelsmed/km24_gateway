#!/usr/bin/env python3
import requests

GATEWAY_URL = "https://km24-gateway.fly.dev"
GATEWAY_API_KEY = "km24_01K81733EHQ206K8G3YGTGAHE1"

# Hent moduler
try:
    response = requests.get(
        f"{GATEWAY_URL}/modules",
        headers={"X-API-Key": GATEWAY_API_KEY},
        timeout=30
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📋 Antal moduler: {data['count']}\n")
        
        print("=" * 70)
        print("ALLE TILGÆNGELIGE MODULER:")
        print("=" * 70 + "\n")
        
        for item in data['items']:
            print(f"{item['emoji']} ID: {item['id']:4d} - {item['title']}")
            if 'shortDescription' in item:
                print(f"   📝 {item['shortDescription']}")
            print(f"   ✓ Aktiv: {item['activated']}\n")
    else:
        print(f"Fejl: {response.text}")
        
except Exception as e:
    print(f"Fejl: {e}")


