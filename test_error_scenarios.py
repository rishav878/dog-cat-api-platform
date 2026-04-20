#!/usr/bin/env python3
"""
Test all error scenarios to verify error handling works correctly
"""
import requests
import json
from PIL import Image
import io
import numpy as np

def test_error_scenarios():
    """Test all error scenarios"""
    base_url = "http://localhost:8000"
    
    print("=== Testing All Error Scenarios ===\n")
    
    # Test 1: 401 - Missing API Key
    print("1. Testing 401 - Missing API Key")
    try:
        response = requests.post(f"{base_url}/v1/classify", files={'image': ('test.jpg', b'fake', 'image/jpeg')})
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 2: 401 - Invalid API Key
    print("2. Testing 401 - Invalid API Key")
    try:
        response = requests.post(f"{base_url}/v1/classify", 
                               files={'image': ('test.jpg', b'fake', 'image/jpeg')},
                               headers={'X-API-Key': 'invalid-key'})
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 3: 401 - Malformed API Key
    print("3. Testing 401 - Malformed API Key")
    try:
        response = requests.post(f"{base_url}/v1/classify", 
                               files={'image': ('test.jpg', b'fake', 'image/jpeg')},
                               headers={'X-API-Key': 'bad'})
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 4: 400 - Invalid file type
    print("4. Testing 400 - Invalid file type")
    try:
        response = requests.post(f"{base_url}/v1/classify", 
                               files={'image': ('test.txt', b'fake', 'text/plain')},
                               headers={'X-API-Key': 'dc-BtubbSTrn91DlHZiKwAglIVSS8Ha5qE7ALu43Ib5HxI'})
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 5: 400 - Empty file
    print("5. Testing 400 - Empty file")
    try:
        response = requests.post(f"{base_url}/v1/classify", 
                               files={'image': ('empty.jpg', b'', 'image/jpeg')},
                               headers={'X-API-Key': 'dc-BtubbSTrn91DlHZiKwAglIVSS8Ha5qE7ALu43Ib5HxI'})
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 6: 400 - Large file (simulate)
    print("6. Testing 400 - Large file (simulated)")
    try:
        # Create a large file (over 10MB)
        large_data = b'x' * (11 * 1024 * 1024)  # 11MB
        response = requests.post(f"{base_url}/v1/classify", 
                               files={'image': ('large.jpg', large_data, 'image/jpeg')},
                               headers={'X-API-Key': 'dc-BtubbSTrn91DlHZiKwAglIVSS8Ha5qE7ALu43Ib5HxI'})
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    # Test 7: Success case (should work)
    print("7. Testing Success Case")
    try:
        # Create a valid small image
        img = Image.new('RGB', (224, 224), color='brown')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        response = requests.post(f"{base_url}/v1/classify", 
                               files={'image': ('valid.jpg', img_bytes, 'image/jpeg')},
                               headers={'X-API-Key': 'dc-BtubbSTrn91DlHZiKwAglIVSS8Ha5qE7ALu43Ib5HxI'})
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   Success! Prediction: {result.get('prediction')}, Confidence: {result.get('confidence')}")
        else:
            print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   Error: {e}")
    print()
    
    print("=== Error Scenario Testing Complete ===")

if __name__ == "__main__":
    test_error_scenarios()
