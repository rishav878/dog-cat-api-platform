import numpy as np
from PIL import Image
import io


def predict(model, image_array: np.ndarray):
    """
    Run prediction on preprocessed image array.
    Returns (label, confidence)
    """
    if model == "dummy":
        # Dummy prediction for testing without a real model
        import random
        label = random.choice(["dog", "cat"])
        confidence = round(random.uniform(0.75, 0.99), 4)
        return label, confidence

    predictions = model.predict(image_array, verbose=0)
    score = float(predictions[0][0])

    # Assuming: 0 = cat, 1 = dog (standard binary classification)
    if score > 0.5:
        label = "dog"
        confidence = round(score, 4)
    else:
        label = "cat"
        confidence = round(1.0 - score, 4)

    return label, confidence


def preprocess_image(image_bytes: bytes, target_size=(224, 224)):
    """
    Preprocess raw image bytes into model-ready numpy array.
    Returns (image_array, width, height)
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    original_size = img.size  # (width, height)
    img = img.resize(target_size)
    img_array = np.array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)  # shape: (1, 224, 224, 3)
    return img_array, original_size[0], original_size[1]
