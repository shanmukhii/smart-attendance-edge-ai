import face_recognition
import numpy as np
from device.utils.face_encoder import FaceEncoder

class FaceRecognizer:
    def __init__(self):
        self.encoder = FaceEncoder()
        self.known_encodings = []
        self.known_user_ids = []
        self.load_known_faces()
    
    def load_known_faces(self):
        """Load all known face encodings from local storage"""
        self.known_encodings, self.known_user_ids = self.encoder.load_all_encodings()
    
    def encode_face(self, image):
        """
        Generate face encoding from image
        Returns: 128-dimensional encoding or None
        """
        # Convert BGR to RGB (OpenCV uses BGR, face_recognition uses RGB)
        rgb_image = image[:, :, ::-1]
        
        # Get face encodings
        encodings = face_recognition.face_encodings(rgb_image)
        
        if len(encodings) > 0:
            return encodings[0]
        return None
    
    def recognize_face(self, face_encoding, tolerance=0.6):
        """
        Compare face encoding with known faces
        Returns: (user_id, confidence) or (None, 0)
        """
        if len(self.known_encodings) == 0:
            return None, 0
        
        # Compare with all known faces
        distances = face_recognition.face_distance(self.known_encodings, face_encoding)
        
        if len(distances) > 0:
            best_match_index = np.argmin(distances)
            best_distance = distances[best_match_index]
            
            if best_distance < tolerance:
                user_id = self.known_user_ids[best_match_index]
                confidence = 1 - best_distance  # Convert distance to confidence
                return user_id, confidence
        
        return None, 0
    
    def register_face(self, user_id, image):
        """
        Register a new face encoding
        Returns: True if successful, False otherwise
        """
        encoding = self.encode_face(image)
        
        if encoding is not None:
            # Save encoding to local file
            self.encoder.save_encoding(user_id, encoding)
            
            # Reload known faces
            self.load_known_faces()
            return True
        
        return False
    
    def recognize_from_frame(self, frame):
        """
        Detect and recognize faces in a frame
        Returns: list of (user_id, confidence, location) tuples
        """
        # Convert BGR to RGB
        rgb_frame = frame[:, :, ::-1]
        
        # Find all face locations and encodings
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        results = []
        for encoding, location in zip(face_encodings, face_locations):
            user_id, confidence = self.recognize_face(encoding)
            results.append((user_id, confidence, location))
        
        return results

# Global recognizer instance
recognizer = FaceRecognizer()
