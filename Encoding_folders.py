"""
Encoding_folders.py  —  Face Encoding Pipeline
Encodes all images in dataset/ using face_recognition,
saves results to models/enc.picke for clustering in final_encoding.py.
"""

import glob
import face_recognition
import pickle
import cv2
import os

BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR  = os.path.join(BASE_DIR, 'dataset')
MODEL_DIR    = os.path.join(BASE_DIR, 'models')
ENCODING_OUT = os.path.join(MODEL_DIR, 'enc.picke')

os.makedirs(MODEL_DIR, exist_ok=True)

image_paths = glob.glob(os.path.join(DATASET_DIR, '*'))
print(f'[EPIANN] Found {len(image_paths)} images to encode')

data = []
for i, img_path in enumerate(image_paths):
    print(f'[EPIANN] Encoding image {i+1}/{len(image_paths)}')
    img   = cv2.imread(img_path)
    rgb   = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    boxes = face_recognition.face_locations(rgb)
    encs  = face_recognition.face_encodings(rgb, boxes)
    data.extend([
        {'imgpath': img_path, 'box': box, 'encodings': enc}
        for (box, enc) in zip(boxes, encs)
    ])

with open(ENCODING_OUT, 'wb') as f:
    f.write(pickle.dumps(data))

print(f'[EPIANN] Encodings saved to {ENCODING_OUT}')
