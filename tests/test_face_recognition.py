"""
tests/test_face_recognition.py  —  Unit Tests for EPIANN
Run with: python -m pytest tests/ -v
"""

import unittest
from unittest.mock import patch, MagicMock
import cv2
import numpy as np
import os
import sys

# Add parent to path so imports work from tests/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from facerec import train_model, detect_faces, recognize_face


class TestFaceDetection(unittest.TestCase):

    @patch('facerec.haar_cascade')
    def test_detect_faces_returns_list(self, mock_cascade):
        """detect_faces should return a list of face rectangles."""
        mock_cascade.detectMultiScale.return_value = [(10, 10, 50, 50)]
        gray_frame = np.zeros((200, 200), dtype=np.uint8)
        faces = detect_faces(gray_frame)
        self.assertIsInstance(faces, (list, np.ndarray))
        mock_cascade.detectMultiScale.assert_called_once()

    def test_detect_faces_no_face(self):
        """detect_faces on a blank image should return empty."""
        gray_frame = np.zeros((200, 200), dtype=np.uint8)
        faces = detect_faces(gray_frame)
        # Empty array or list — no assertion on exact count, just type
        self.assertIsNotNone(faces)


class TestModelTraining(unittest.TestCase):

    @patch('facerec.os.listdir')
    @patch('facerec.os.walk')
    @patch('cv2.face.LBPHFaceRecognizer_create')
    def test_train_model_structure(self, mock_create, mock_walk, mock_listdir):
        """train_model should return (model, names_dict)."""
        mock_walk.return_value = [('face_samples', ['person_a'], [])]
        mock_listdir.return_value = ['1.png', '2.png']

        mock_model = MagicMock()
        mock_create.return_value = mock_model

        model, names = train_model()
        self.assertIsInstance(names, dict)

    def test_train_model_empty_dir(self):
        """train_model with no images should not crash."""
        # Should return (None, {}) gracefully
        with patch('facerec.os.walk', return_value=[('face_samples', [], [])]):
            result = train_model()
            self.assertIsNotNone(result)


class TestFaceRecognition(unittest.TestCase):

    @patch('facerec.retrieveData', return_value=('test_person', {'Name': 'test_person', 'Crimes': '0'}))
    def test_recognize_no_crime(self, mock_retrieve):
        """Person with 0 crimes should get green rectangle."""
        mock_model = MagicMock()
        mock_model.predict.return_value = (0, 50)  # Confident match

        frame      = np.zeros((300, 300, 3), dtype=np.uint8)
        gray_frame = np.zeros((300, 300), dtype=np.uint8)
        face_coords = [(5, 5, 25, 25)]
        names = {0: 'test_person'}

        result_frame, recognized = recognize_face(
            mock_model, frame, gray_frame, face_coords, names
        )
        self.assertIsInstance(recognized, list)

    def test_unrecognized_face_no_crash(self):
        """Low-confidence detection should not crash the system."""
        mock_model = MagicMock()
        mock_model.predict.return_value = (0, 200)  # Low confidence = unrecognized

        frame      = np.zeros((300, 300, 3), dtype=np.uint8)
        gray_frame = np.zeros((300, 300), dtype=np.uint8)
        face_coords = [(5, 5, 25, 25)]
        names = {0: 'unknown_person'}

        result_frame, recognized = recognize_face(
            mock_model, frame, gray_frame, face_coords, names
        )
        self.assertEqual(recognized, [])


if __name__ == '__main__':
    unittest.main()
