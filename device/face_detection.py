import cv2
import numpy as np

class FaceDetector:
    def __init__(self):
        # Load Haar Cascade for face detection
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
    
    def detect_faces(self, frame):
        """
        Detect faces in a frame
        Returns: list of (x, y, w, h) tuples for each detected face
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        return faces
    
    def draw_faces(self, frame, faces, labels=None):
        """Draw rectangles around detected faces"""
        for i, (x, y, w, h) in enumerate(faces):
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            if labels and i < len(labels):
                label = labels[i]
                cv2.putText(frame, label, (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        
        return frame
    
    def get_face_region(self, frame, face_location):
        """Extract face region from frame"""
        x, y, w, h = face_location
        return frame[y:y+h, x:x+w]

# Global detector instance
detector = FaceDetector()
