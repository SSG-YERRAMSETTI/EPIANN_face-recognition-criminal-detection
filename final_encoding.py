"""
final_encoding.py  —  DBSCAN Clustering for Unknown Face Grouping
Loads encodings from models/enc.picke, clusters them with DBSCAN,
and saves grouped face images into face_samples/id<N>/ folders.
"""

import pickle
import numpy as np
from sklearn.cluster import DBSCAN
import cv2
import os
from tqdm import tqdm

BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR       = os.path.join(BASE_DIR, 'models')
ENCODING_FILE   = os.path.join(MODEL_DIR, 'enc.picke')
FACE_SAMPLES    = os.path.join(BASE_DIR, 'face_samples')

if not os.path.exists(ENCODING_FILE):
    print(f'[EPIANN] ERROR: Encoding file not found at {ENCODING_FILE}')
    print('[EPIANN] Run Encoding_folders.py first to generate encodings.')
    exit(1)

data      = pickle.loads(open(ENCODING_FILE, 'rb').read())
data      = np.array(data)
encodings = [d['encodings'] for d in data]

print('[EPIANN] Running DBSCAN clustering...')
clt = DBSCAN(metric='euclidean', n_jobs=-1)
clt.fit(encodings)

label_ids        = np.unique(clt.labels_)
num_unique_faces = len(np.where(label_ids > -1)[0])
print(f'[EPIANN] Unique faces identified: {num_unique_faces}')

os.makedirs(FACE_SAMPLES, exist_ok=True)

for label_id in tqdm(label_ids, desc='Saving grouped faces'):
    idxs = np.where(clt.labels_ == label_id)[0]
    idxs = np.random.choice(idxs, size=min(25, len(idxs)), replace=False)

    folder = os.path.join(FACE_SAMPLES, f'id{label_id}')
    os.makedirs(folder, exist_ok=True)

    for i in idxs:
        img = cv2.imread(data[i]['imgpath'])
        if img is not None:
            cv2.imwrite(os.path.join(folder, f'{i}.jpeg'), img)

print(f'[EPIANN] Face groups saved to {FACE_SAMPLES}')
