import cv2

# Thử mở camera (số 0) hoặc một file video bất kỳ
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Hiển thị frame - Bước đầu của thị giác máy tính
    cv2.imshow('Kiem tra Camera - DeepTrust Project', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()