import os
import cv2
import numpy as np
import tensorflow as tf
from mtcnn import MTCNN
from django.conf import settings

# 1. Nạp Model một lần duy nhất để tối ưu hiệu năng
MODEL_PATH = os.path.join(settings.BASE_DIR, 'models', 'best_deepfake_model.h5')

_MODEL = None


def get_model():
    global _MODEL
    if _MODEL is None:
        print("--- Đang nạp bộ não AI (InceptionV3)... ---")
        _MODEL = tf.keras.models.load_model(MODEL_PATH)
        print("--- Nạp AI thành công! ---")
    return _MODEL


# Khởi tạo bộ cắt mặt
face_detector = MTCNN()


# --- HÀM HỖ TRỢ XỬ LÝ KHUÔN MẶT ---
def preprocess_face(frame):
    """Cắt mặt, resize và chuẩn hóa ảnh để đưa vào AI"""
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_detector.detect_faces(img_rgb)

    if results:
        x, y, w, h = results[0]['box']
        x, y = max(0, x), max(0, y)
        face = frame[y:y + h, x:x + w]

        # Tiền xử lý chuẩn InceptionV3
        face = cv2.resize(face, (224, 224))
        face = face.astype('float32') / 255.0
        return face
    return None


# --- PHÂN TÍCH VIDEO (NHIỀU FRAME) ---
def predict_deepfake(video_path):
    model = get_model()
    cap = cv2.VideoCapture(video_path)
    faces = []

    # Lấy 10 khung hình đại diện
    for i in range(10):
        ret, frame = cap.read()
        if not ret: break

        cap.set(cv2.CAP_PROP_POS_FRAMES, i * 15)

        processed_face = preprocess_face(frame)
        if processed_face is not None:
            faces.append(processed_face)

    cap.release()

    if not faces:
        return 0.5, "Không tìm thấy mặt trong video"

    # Dự đoán và lấy trung bình
    predictions = model.predict(np.array(faces))
    avg_score = np.mean(predictions)
    return float(avg_score), "Thành công"


# --- PHÂN TÍCH ẢNH (1 FRAME DUY NHẤT) ---
def predict_image(image_path):
    model = get_model()
    # Đọc ảnh từ đường dẫn
    frame = cv2.imread(image_path)
    if frame is None:
        return 0.5, "Không thể đọc file ảnh"

    processed_face = preprocess_face(frame)

    if processed_face is not None:
        # Thêm 1 chiều (batch size = 1) để khớp đầu vào AI
        face_input = np.expand_dims(processed_face, axis=0)
        prediction = model.predict(face_input)
        return float(prediction[0][0]), "Thành công"

    return 0.5, "Không tìm thấy mặt trong ảnh"