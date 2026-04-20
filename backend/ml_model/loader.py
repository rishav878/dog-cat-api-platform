import os
import numpy as np
from backend.config import settings

_model = None


def load_model():
    global _model
    if _model is None:
        try:
            import tensorflow as tf
            model_path = settings.MODEL_PATH
            if not os.path.exists(model_path):
                print(f"[WARNING] Model file not found at {model_path}. Using dummy model for testing.")
                _model = "dummy"
            else:
                _model = tf.keras.models.load_model(model_path)
                print(f"[INFO] Model loaded successfully from {model_path}")
        except Exception as e:
            print(f"[ERROR] Failed to load model: {e}")
            _model = "dummy"
    return _model


def get_model():
    return _model
