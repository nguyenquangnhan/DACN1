import tensorflow as tf
from tensorflow.keras.models import load_model
import numpy as np
import cv2

def load_deepfake_model(model_path):
    # Load model đã train từ Colab
    model = load_model(model_path)
    return model

def preprocess_frame(frame):
    # Resize và chuẩn hóa giống hệt lúc train
    face = cv2.resize(frame, (224, 224))
    face = face.astype('float32') / 255.0
    face = np.expand_dims(face, axis=0)
    return face