#!/usr/bin/env python3
"""
Test the classification endpoint with a simple image
"""
import requests
import json
from PIL import Image
import io
import numpy as np

def create_test_image():
    """Create a simple test image (colored rectangle)"""
    # Create a simple 224x224 image
    img = Image.new('RGB', (224, 224), color='brown')  # Brown color like a dog
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes

def test_classification():
    """Test the classification endpoint"""
    api_key = "dc-BtubbSTrn91DlHZiKwAglIVSS8Ha5qE7ALu43Ib5HxI"
    url = "http://localhost:8000/v1/classify"
    
    # Create test image
    image_bytes = create_test_image()
    
    # Prepare the request
    headers = {
        "X-API-Key": api_key
    }
    
    files = {
        'image': ('test_dog.jpg', image_bytes, 'image/jpeg')
    }
    
    try:
        print("Testing classification endpoint...")
        print(f"URL: {url}")
        print(f"API Key: {api_key}")
        print(f"Image size: {len(image_bytes.getvalue())} bytes")
        
        response = requests.post(url, headers=headers, files=files, timeout=30)
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ SUCCESS - Classification Result:")
            print(json.dumps(result, indent=2))
            
            # Check if response matches expected format
            if "prediction" in result and "confidence" in result:
                print(f"\n🎯 Expected format confirmed:")
                print(f"   Prediction: {result['prediction']}")
                print(f"   Confidence: {result['confidence']}")
            else:
                print("\n❌ Response format doesn't match expected structure")
        else:
            print(f"\n❌ ERROR - Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"\n❌ EXCEPTION: {str(e)}")

if __name__ == "__main__":
    test_classification()
