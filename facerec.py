"""
facerec.py  —  Face Recognition Engine
EPIANN: Efficient Person Identification using Artificial Neural Networks

Two detection approaches:
  - Haar Cascade (traditional OpenCV) — fast, CPU-friendly
  - MTCNN (deep learning) — more accurate, especially on varied angles

Recognition: LBPH (Local Binary Pattern Histogram) face recognizer
"""

import cv2
import numpy as np
import os
import pygame
from PIL import Image

# ── Paths (relative to this file) ──────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, 'models')
DATA_DIR  = os.path.join(BASE_DIR, 'data')

HAAR_CASCADE_PATH  = os.path.join(MODEL_DIR, 'face_cascade.xml')
FACE_SAMPLES_PATH  = os.path.join(BASE_DIR, 'face_samples')
ALERT_SOUND_PATH   = os.path.join(BASE_DIR, 'alert.mp3')

size = 2
haar_cascade = cv2.CascadeClassifier(HAAR_CASCADE_PATH)

# ── Audio ──────────────────────────────────────────────────────────────────────
pygame.init()

def play_safe_sound():
    """Green alert — recognized, no criminal record."""
    try:
        pygame.mixer.music.load(os.path.join(BASE_DIR, 'safe.mp3'))
        pygame.mixer.music.play()
    except Exception:
        pass

def play_alert_sound():
    """Red alert — recognized, criminal record found."""
    try:
        pygame.mixer.music.load(ALERT_SOUND_PATH)
        pygame.mixer.music.play()
    except Exception:
        pass


# ── Part 1: Train LBPH Model ──────────────────────────────────────────────────

def train_model():
    """
    Walk face_samples/ directory, train an LBPH face recognizer.
    Each subdirectory name becomes a person's label.
    Returns (model, names_dict).
    """
    model = cv2.face.LBPHFaceRecognizer_create()
    fn_dir = FACE_SAMPLES_PATH

    print('[EPIANN] Training LBPH model from:', fn_dir)

    images, labels, names, id_ = [], [], {}, 0

    for (subdirs, dirs, files) in os.walk(fn_dir):
        for subdir in dirs:
            names[id_] = subdir
            subject_path = os.path.join(fn_dir, subdir)
            for filename in os.listdir(subject_path):
                f_name, f_ext = os.path.splitext(filename)
                if f_ext.lower() not in ['.png', '.jpg', '.jpeg', '.gif', '.pgm']:
                    print(f'[EPIANN] Skipping {filename} — unsupported format')
                    continue
                path = os.path.join(subject_path, filename)
                images.append(cv2.imread(path, 0))
                labels.append(int(id_))
            id_ += 1

    if not images:
        print('[EPIANN] WARNING: No training images found in face_samples/')
        return (None, {})

    images = np.array(images)
    labels = np.array(labels)
    model.train(images, labels)
    print(f'[EPIANN] Model trained on {len(images)} images across {len(names)} identities')
    return (model, names)


# ── Part 2: Haar Cascade Detection ────────────────────────────────────────────

def detect_faces(gray_frame):
    """
    Detect faces using Haar Cascade.
    Returns list of face rectangles scaled back by `size`.
    """
    global size, haar_cascade
    mini_frame = cv2.resize(
        gray_frame,
        (int(gray_frame.shape[1] / size), int(gray_frame.shape[0] / size))
    )
    faces = haar_cascade.detectMultiScale(mini_frame)
    return faces


# ── Part 3: MTCNN Detection (deep learning alternative) ───────────────────────

try:
    from mtcnn import MTCNN
    _mtcnn_detector = MTCNN()
    MTCNN_AVAILABLE = True
except ImportError:
    MTCNN_AVAILABLE = False
    print('[EPIANN] mtcnn not installed — MTCNN detection disabled')

def detect_faces_mtcnn(gray_frame):
    """
    Detect faces using MTCNN — more robust on varied angles.
    Falls back to Haar Cascade if MTCNN is not installed.
    """
    if not MTCNN_AVAILABLE:
        return detect_faces(gray_frame)

    bgr_frame = cv2.cvtColor(gray_frame, cv2.COLOR_GRAY2BGR)
    faces = _mtcnn_detector.detect_faces(bgr_frame)
    return [[f['box'][0], f['box'][1], f['box'][2], f['box'][3]] for f in faces]


# ── Part 4: Recognition with Color-Coded Alerts ───────────────────────────────

def recognize_face(model, frame, gray_frame, face_coords, names):
    """
    Identify each detected face against the trained LBPH model.
    Looks up criminal record from database and applies color-coded overlay:
      - Green  : identified, no criminal record
      - Red    : identified, criminal record found  → plays alert sound
      - Orange : face detected but not identified
    """
    from handler import retrieveData

    (img_width, img_height) = (112, 92)
    recognized = []
    recog_names = []

    for i in range(len(face_coords)):
        face_i = face_coords[i]
        (x, y, w, h) = [v * size for v in face_i]

        face = gray_frame[y:y + h, x:x + w]
        face_resize = cv2.resize(face, (img_width, img_height))
        prediction, confidence = model.predict(face_resize)

        if confidence < 95:
            name = names.get(prediction, 'Unknown')
            _, crim_data = retrieveData(name)

            if 'Crimes' in crim_data:
                crimes = int(crim_data['Crimes']) if str(crim_data['Crimes']).isdigit() else 0
                color  = (0, 255, 0) if crimes == 0 else (0, 0, 255)
                sound  = play_safe_sound if crimes == 0 else play_alert_sound
            else:
                color = (0, 255, 0)
                sound = play_safe_sound

            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 3)

            if name not in recog_names:
                recog_names.append(name)
                recognized.append((name.capitalize(), confidence))
                text_w, _ = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
                font_scale = min(w / text_w, 1)
                cv2.putText(frame, name, (x, y + h + 22),
                            cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, 3, cv2.LINE_AA)
                sound()
        else:
            # Not identified — orange
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 165, 255), 5)
            text_w, _ = cv2.getTextSize('Not Identified', cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
            font_scale = min(w / text_w, 1)
            cv2.putText(frame, 'Not Identified', (x, y + h + 25),
                        cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 165, 255), 2, cv2.LINE_AA)

    return (frame, recognized)
