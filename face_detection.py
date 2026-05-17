"""
face_detection.py  —  Face Sample Collection
Captures face samples from a video file or webcam and saves
them to the dataset/ folder for training.
"""

import numpy as np
import cv2
import os

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, 'models')
HAAR_PATH = os.path.join(MODEL_DIR, 'haarcascade_frontalface_default.xml')
DATASET_DIR = os.path.join(BASE_DIR, 'dataset')


def detect(path):
    """
    Capture faces from a video file or webcam (path=0 for webcam).
    Saves up to 100 face samples as grayscale images in dataset/.
    """
    os.makedirs(DATASET_DIR, exist_ok=True)

    facedetect = cv2.CascadeClassifier(HAAR_PATH)
    cam = cv2.VideoCapture(path)
    sample_num = 0

    print(f'[EPIANN] Capturing face samples from: {path}')

    while True:
        ret, img = cam.read()
        if not ret:
            break

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = facedetect.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            sample_num += 1
            cv2.imwrite(
                os.path.join(DATASET_DIR, f'{sample_num}.jpg'),
                gray[y:y + h, x:x + w]
            )
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.waitKey(1)

        cv2.imshow('Face Capture', img)
        cv2.waitKey(1)

        if sample_num > 100:
            print(f'[EPIANN] Collected {sample_num} face samples')
            break

    cam.release()
    cv2.destroyAllWindows()
