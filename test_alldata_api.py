#!/usr/bin/env python3
"""
Test AllData API and get fresh cookies
"""

import requests
import json


def test_api_with_cookies(cookies_dict):
    """Test API call with provided cookies"""
    
    url = "https://my-alldata.diagvctech.com/external-api-alldata-com/ADAG/car-lookup/v3/years"
    params = {
        'locale': 'en_US',
        'region': 'Region_1',
        'has-repair-data': 'true'
    }
    
    # Convert to requests format
    cookies_jar = requests.cookies.RequestsCookieJar()
    for name, value in cookies_dict.items():
        cookies_jar.set(name, value, domain='.diagvctech.com')
    
    headers = {
        'accept': 'application/json',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        print(f"🔍 Testing API: {url}")
        print(f"📝 Params: {params}")
        print(f"🍪 Cookies: {list(cookies_dict.keys())}")
        print()
        
        response = requests.get(url, params=params, cookies=cookies_jar, headers=headers, timeout=30)
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📄 Content Type: {response.headers.get('content-type')}")
        print()
        
        if response.status_code == 200:
            try:
                data = response.json()
                print("✅ API Response (JSON):")
                print(json.dumps(data, indent=2)[:500])
                
                if 'items' in data:
                    print(f"\n✅ Found {len(data['items'])} years")
                    for item in data['items'][:5]:
                        print(f"   - {item.get('title')}")
                
                return True
            except json.JSONDecodeError:
                print("❌ Response is not JSON")
                print(f"Response text: {response.text[:500]}")
                return False
        else:
            print(f"❌ API call failed with status {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    print("="*80)
    print("🧪 ALLDATA API TESTER")
    print("="*80)
    print()
    
    # Test with current cookies
    cookies = {
        'dr-token': 'lSOEAfxnvyT4QxP5QwWf0VJvVezH7b0G4HYvW9Ik',
        'device-access': 'hV6YFJwNqXZA3lixsI4nwG05QiTW5Dvc',
        'fhost_session': 'eyJpdiI6Imtpb0tBYlUvK3YxVEpPWENmc1NVOFE9PSIsInZhbHVlIjoieko0c2RqS1g5Vzdmdk13UEp0U3o2cmVZSmRaUW1sb2MvUTRrWVhsYUN1VHl4c2VtNDhFNEl0Rm4veG5pN2xjTHZDeHdTWlpPMVhLd0QveU52N0pzdlJJRTlhMHR2ZXFnT3YzSndTeThmM0ZiZUY2azdzQWdDVlErcFBJWXQyR2MiLCJtYWMiOiI1NmNmNThiNWYxZjM3ZjM5NTc4OGYxZDFhMzRiMTAyZDE2YjNmMzU4YzgzOWQ1YjE2YzcwY2ZhZTJiYjNjZTRlIiwidGFnIjoiIn0=',
    }
    
    success = test_api_with_cookies(cookies)
    
    print()
    print("="*80)
    if success:
        print("✅ API is working! You can run the crawler.")
        print("   Run: python3 alldata_crawler_system.py")
    else:
        print("❌ API test failed!")
        print()
        print("📝 To fix:")
        print("   1. Open browser and login to https://web.diagvctech.com")
        print("   2. Navigate to https://my-alldata.diagvctech.com/migrate/repair/")
        print("   3. Open DevTools (F12) → Application → Cookies")
        print("   4. Copy these cookies:")
        print("      - dr-token")
        print("      - device-access")
        print("      - fhost_session")
        print("   5. Update cookies in alldata_crawler_system.py")
    print("="*80)


if __name__ == "__main__":
    main()
