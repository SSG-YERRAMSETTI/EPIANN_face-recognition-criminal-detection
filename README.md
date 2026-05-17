<div align="center">

# EPIANN

**Efficient Person Identification using Artificial Neural Networks**

[![Published](https://img.shields.io/badge/Published-Springer%20BVRITHCON--2023-8A2BE2?style=flat-square&logo=google-scholar&logoColor=white)](https://doi.org/10.1007/978-981-95-0144-1_25)
[![DOI](https://img.shields.io/badge/DOI-10.1007%2F978--981--95--0144--1__25-blue?style=flat-square)](https://doi.org/10.1007/978-981-95-0144-1_25)
[![Python](https://img.shields.io/badge/Python-3.8--3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.2+-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

</div>

---

> This project was published as a research paper at the **International Conference BVRITHCON-2023** (Springer). If you use this work, please see [CITATION.md](CITATION.md).

**[📄 Read the Paper →](https://doi.org/10.1007/978-981-95-0144-1_25)**

---

## Overview

EPIANN is a real-time facial recognition and criminal identification system. It detects faces in a live camera feed or video, matches them against a registered database, checks each identity against a criminal record, and produces an immediate visual and audio alert — color-coded by threat level.

The system was designed with high-security access control in mind: airports, corporate facilities, or any environment where fast, automated identity verification matters. It runs entirely on-device with no external API calls.

---

## How It Works

**Detection → Recognition → Database Lookup → Alert**

```
Camera Feed / Video
       │
       ▼
 Face Detection
  ┌────────────────────────────────┐
  │  Method A: Haar Cascade        │  ← Fast, CPU-efficient
  │  Method B: MTCNN (deep learn.) │  ← More accurate, varied angles
  └────────────────────────────────┘
       │
       ▼
 LBPH Face Recognizer
 (trained on face_samples/)
       │
       ▼
 Criminal Database Lookup
 (data/Criminal.csv)
       │
  ┌────┴──────────────────────────────┐
  │  🟢 Green  — Known, no record     │
  │  🔴 Red    — Known, has record    │  → Audio alert triggered
  │  🟠 Orange — Unknown face         │
  └───────────────────────────────────┘
```

---

## What's Inside

**Two Face Detection Methods**

The system supports two detection pipelines which can be swapped at runtime:

- **Haar Cascade** (`detect_faces`) — OpenCV's classic approach. Lightweight, runs well on CPU, fast enough for real-time use on modest hardware.
- **MTCNN** (`detect_faces_mtcnn`) — A deep learning detector that handles varied lighting, angles, and partial occlusion significantly better than Haar. Falls back to Haar Cascade if `mtcnn` isn't installed.

**LBPH Face Recognizer**

Recognition uses OpenCV's LBPH (Local Binary Pattern Histogram) algorithm trained on face samples organized by identity. Each training subfolder in `face_samples/` becomes a recognized person. The recognizer returns a confidence score — anything below 95 is treated as a confident match.

**Color-Coded Alert System**

Every identified face gets a colored bounding box drawn in real time:
- **Green** — person is in the database, no criminal record
- **Red** — person is in the database with one or more recorded offenses — audio alert fires immediately
- **Orange** — face was detected but doesn't match anyone in the database

**Criminal Database**

A simple CSV-based store (`data/Criminal.csv`) holds identity records: name, father's name, gender, date of birth, and crime count. Easy to expand — no database server required.

---

## Project Structure

```
EPIANN/
│
├── facerec.py              ← Core recognition engine (LBPH + alerts)
├── face_detection.py       ← Face sample collection utility
├── home.py                 ← Main application window (Tkinter)
├── main.py                 ← Login / registration screen
├── handler.py              ← Criminal database read/write
├── dbHandler.py            ← GUI page layout utilities
├── register.py             ← Face registration for new identities
├── Encoding_folders.py     ← Encodes dataset/ images → enc.picke
├── final_encoding.py       ← DBSCAN clustering of encoded faces
├── alert.mp3               ← Alert sound for criminal detection
│
├── data/
│   ├── Criminal.csv        ← Criminal records database
│   └── Companies.csv       ← Location / company directory
│
├── models/
│   ├── face_cascade.xml              ← Haar Cascade classifier
│   ├── haarcascade_frontalface_default.xml
│   └── enc.picke                     ← Pre-computed face encodings
│
├── face_samples/           ← Training data (one subfolder per person)
│   └── README.md           ← Instructions for adding training samples
│
└── tests/
    └── test_face_recognition.py
```

---

## Getting Started

### Requirements

- **Python** 3.8 – 3.11
- **OS** — Windows 10/11, macOS, Ubuntu 18.04+
- Webcam or video file for live testing

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/SSG-YERRAMSETTI/EPIANN.git
cd EPIANN
```

**2. Create a virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> **Note on dlib:** Installing `dlib` requires CMake. On Windows, install [CMake](https://cmake.org/download/) and [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) first. On macOS: `brew install cmake`. On Ubuntu: `sudo apt install cmake build-essential`.

---

## Adding People to the System

Before running recognition, you need training samples for anyone the system should identify.

**1. Create a folder inside `face_samples/` named after the person:**
```
face_samples/
├── john_doe/
│   ├── 1.jpg
│   ├── 2.jpg
│   └── ...
└── jane_smith/
    ├── 1.jpg
    └── ...
```

**2. Or capture samples automatically from a video/webcam:**
```python
from face_detection import detect
detect(0)           # 0 = webcam
detect('video.mp4') # or a video file
```

This saves 100 face crops to `dataset/` which you can then organize into `face_samples/`.

**3. Add the person to the criminal database** (`data/Criminal.csv`):
```csv
Name,Father's Name,Gender,DOB,Crimes
John Doe,James Doe,Male,1990-05-15,0
```
Set `Crimes` to `0` for no record, or any positive integer for criminal offenses.

---

## Running the System

**Start the application:**
```bash
python main.py
```

This opens the login/register screen. After logging in, the main dashboard gives access to:
- **Live Camera Mode** — real-time detection from webcam
- **Video Mode** — process a pre-recorded video file
- **Register New Person** — add a new identity to the system

---

## Running Tests

```bash
pip install pytest
python -m pytest tests/ -v
```

---

## Research Context

This system was developed and evaluated as part of undergraduate research in AI/ML at GIET (Godavari Institute of Engineering and Technology), Andhra Pradesh, India. The research focused on the accuracy and efficiency tradeoffs between traditional (Haar Cascade + LBPH) and deep learning (MTCNN) approaches to real-time face detection, with a practical emphasis on deployment in constrained hardware environments.

**Published paper:** *Efficient Person Identification using Artificial Neural Networks*
International Conference BVRITHCON-2023 · Springer
[doi.org/10.1007/978-981-95-0144-1_25](https://doi.org/10.1007/978-981-95-0144-1_25)

To cite this work, see [CITATION.md](CITATION.md).

---

## Author

**Satya Sai Ganesh Yerramsetti**
MS Computer Science — University of North Texas

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=flat-square&logo=linkedin)](https://linkedin.com/in/satya-sai-ganesh-yerramsetti-2a204424b)
[![GitHub](https://img.shields.io/badge/GitHub-SSG--YERRAMSETTI-181717?style=flat-square&logo=github)](https://github.com/SSG-YERRAMSETTI)
[![Email](https://img.shields.io/badge/Email-Contact-D14836?style=flat-square&logo=gmail)](mailto:satyasaiganeshyerramsetti@my.unt.edu)

---

<div align="center">
  <sub>If you use this work in your research, please cite the paper. ⭐ on the repo is appreciated too.</sub>
</div>
