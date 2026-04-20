#!/usr/bin/env python3
"""
Test classification with a dog-like image to get expected result
"""
import requests
import json
from PIL import Image
import io
import numpy as np

def create_dog_like_image():
    """Create a dog-like image (golden brown)"""
    # Create a golden brown image (more dog-like)
    img = Image.new('RGB', (224, 224), color=(255, 215, 0))  # Golden color
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes

def test_dog_classification():
    """Test classification with dog-like image"""
    api_key = "dc-BtubbSTrn91DlHZiKwAglIVSS8Ha5qE7ALu43Ib5HxI"
    url = "http://localhost:8000/v1/classify"
    
    # Create dog-like image
    image_bytes = create_dog_like_image()
    
    # Prepare to request
    headers = {
        "X-API-Key": api_key
    }
    
    files = {
        'image': ('test_dog.jpg', image_bytes, 'image/jpeg')
    }
    
    try:
        print("Testing dog classification...")
        print(f"Image size: {len(image_bytes.getvalue())} bytes")
        
        response = requests.post(url, headers=headers, files=files, timeout=30)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ SUCCESS - Classification Result:")
            print(json.dumps(result, indent=2))
            
            # Check if response matches expected format
            if "prediction" in result and "confidence" in result:
                print(f"\n🎯 Expected format confirmed:")
                print(f"   Prediction: {result['prediction']}")
                print(f"   Confidence: {result['confidence']}")
                
                if result['prediction'] == "dog":
                    print(f"   ✅ Got expected 'dog' prediction!")
                else:
                    print(f"   ℹ️  Got '{result['prediction']}' instead of 'dog'")
            else:
                print("\n❌ Response format doesn't match expected structure")
        else:
            print(f"\n❌ ERROR - Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"\n❌ EXCEPTION: {str(e)}")

if __name__ == "__main__":
    test_dog_classification()
