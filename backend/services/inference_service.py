import time
from backend.ml_model.predictor import preprocess_image, predict
from backend.ml_model.loader import get_model


def run_inference(image_bytes: bytes) -> dict:
    """
    Run the full inference pipeline on image bytes.
    Returns dict with prediction, confidence, tokens_used, response_time_ms, image_size_bytes.
    """
    model = get_model()
    start_time = time.time()

    image_array, width, height = preprocess_image(image_bytes)
    label, confidence = predict(model, image_array)

    end_time = time.time()
    response_time_ms = int((end_time - start_time) * 1000)
    tokens_used = round((width * height) / 1000)
    image_size_bytes = len(image_bytes)

    return {
        "prediction": label,
        "confidence": confidence,
        "tokens_used": tokens_used,
        "response_time_ms": response_time_ms,
        "image_size_bytes": image_size_bytes,
    }
