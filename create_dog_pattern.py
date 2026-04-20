#!/usr/bin/env python3
"""
Create a more realistic dog-like image pattern
"""
import numpy as np
from PIL import Image
import io

def create_dog_pattern_image():
    """Create an image with dog-like patterns"""
    # Create a base brown background
    img_array = np.full((224, 224, 3), [139, 69, 19], dtype=np.uint8)  # Brown
    
    # Add some texture/patterns
    np.random.seed(42)  # For reproducible results
    
    # Add darker patches (like dog fur patterns)
    for _ in range(50):
        x, y = np.random.randint(0, 224, 2)
        size = np.random.randint(5, 15)
        color = np.random.randint(80, 120, 3)
        
        x_end = min(x + size, 224)
        y_end = min(y + size, 224)
        img_array[x:x_end, y:y_end] = color
    
    # Add lighter patches (like highlights)
    for _ in range(20):
        x, y = np.random.randint(0, 224, 2)
        size = np.random.randint(3, 8)
        color = np.random.randint(180, 220, 3)
        
        x_end = min(x + size, 224)
        y_end = min(y + size, 224)
        img_array[x:x_end, y:y_end] = color
    
    # Convert to PIL Image
    img = Image.fromarray(img_array)
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes

def test_with_dog_pattern():
    """Test classification with dog pattern image"""
    import requests
    import json
    
    api_key = "dc-BtubbSTrn91DlHZiKwAglIVSS8Ha5qE7ALu43Ib5HxI"
    url = "http://localhost:8000/v1/classify"
    
    # Create dog pattern image
    image_bytes = create_dog_pattern_image()
    
    # Prepare request
    headers = {
        "X-API-Key": api_key
    }
    
    files = {
        'image': ('dog_pattern.jpg', image_bytes, 'image/jpeg')
    }
    
    try:
        print("Testing with dog pattern image...")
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
                    if result['confidence'] >= 0.9:
                        print(f"   🎉 High confidence: {result['confidence']}")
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
    test_with_dog_pattern()
