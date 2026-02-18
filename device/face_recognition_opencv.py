import cv2
import numpy as np
import os
from pathlib import Path

class FaceRecognizer:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.known_encodings = []
        self.known_user_ids = []
        self.encodings_dir = Path(__file__).parent / 'embeddings'
        self.encodings_dir.mkdir(exist_ok=True)
        self.model_trained = False
        self.load_known_faces()
    
    def load_known_faces(self):
        """Load all known face encodings from local storage"""
        self.known_encodings = []
        self.known_user_ids = []
        
        # Load all .npy files from embeddings directory
        for encoding_file in self.encodings_dir.glob('*.npy'):
            try:
                # Convert filename to integer user_id
                user_id = int(encoding_file.stem)
                encoding = np.load(encoding_file)
                self.known_encodings.append(encoding)
                self.known_user_ids.append(user_id)
                print(f"Loaded face encoding for user ID: {user_id}")
            except ValueError:
                print(f"Skipping non-numeric file: {encoding_file}")
            except Exception as e:
                print(f"Error loading encoding {encoding_file}: {e}")
        
        print(f"Total faces loaded: {len(self.known_encodings)}")
        
        # Train recognizer if we have faces
        if len(self.known_encodings) > 0:
            try:
                # LBPH expects 2D images
                faces = []
                for enc in self.known_encodings:
                    try:
                        face_img = enc.reshape(100, 100).astype(np.uint8)
                        # Apply histogram equalization to the training data as well
                        face_img = cv2.equalizeHist(face_img)
                        faces.append(face_img)
                    except Exception as e:
                        print(f"Error processing encoding for training: {e}")
                
                if not faces:
                    self.model_trained = False
                    return

                labels = list(range(len(self.known_user_ids)))
                self.recognizer.train(faces, np.array(labels))
                self.model_trained = True
                print(f"Face recognizer (LBPH) trained with {len(faces)} faces")
            except Exception as e:
                print(f"Error training recognizer: {e}")
                self.model_trained = False
        else:
            print("No faces found to train recognizer")
    
    def encode_face(self, image):
        """
        Generate face encoding from image
        Returns: face encoding or None
        """
        try:
            if image is None:
                return None
            
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            # Use detector to find faces
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) > 0:
                # Get the largest face if multiple detected
                faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
                (x, y, w, h) = faces[0]
                face_roi = gray[y:y+h, x:x+w]
                # Resize to standard size
                face_roi = cv2.resize(face_roi, (100, 100))
                # Apply histogram equalization for consistency
                face_roi = cv2.equalizeHist(face_roi)
                return face_roi.flatten()
        except Exception as e:
            print(f"Error in encode_face: {e}")
        return None
    
    def recognize_face(self, face_encoding, tolerance=100):
        """
        Compare face encoding with known faces
        Returns: (user_id, confidence) or (None, 0)
        """
        if not self.model_trained or len(self.known_encodings) == 0:
            print("No trained model or known faces available")
            return None, 0
        
        try:
            # Reshape encoding back to image
            face_img = face_encoding.reshape(100, 100).astype(np.uint8)
            # Face encoding is already equalized in encode_face
            
            label, distance = self.recognizer.predict(face_img)
            
            print(f"Recognition result - Label Index: {label}, Distance: {distance:.2f}, Max Tolerance: {tolerance}")
            
            # Lower distance value means better match in LBPH
            if distance < tolerance:
                if 0 <= label < len(self.known_user_ids):
                    user_id = self.known_user_ids[label]
                    # Normalize confidence (lower is better)
                    # Use a sigmoid-like mapping or linear normalization
                    # Here we use 1 - (distance / tolerance)
                    normalized_confidence = 1 - (distance / (tolerance * 1.5))
                    normalized_confidence = max(0.1, min(0.99, normalized_confidence))
                    
                    print(f"Recognized user ID: {user_id} with confidence: {normalized_confidence*100:.2f}%")
                    return user_id, normalized_confidence
                else:
                    print(f"Error: Label index {label} out of range for known_user_ids")
            else:
                print(f"No match found (distance {distance:.2f} >= tolerance {tolerance})")
        except Exception as e:
            print(f"Error during recognition: {e}")
        
        return None, 0
    
    def register_face(self, user_id, image):
        """
        Register a new face encoding
        Returns: True if successful, False otherwise
        """
        encoding = self.encode_face(image)
        
        if encoding is not None:
            # Save encoding to local file
            encoding_path = self.encodings_dir / f"{user_id}.npy"
            np.save(encoding_path, encoding)
            
            # Reload known faces
            self.load_known_faces()
            return True
        
        return False
    
    def recognize_from_frame(self, frame):
        """
        Detect and recognize faces in a frame
        Returns: list of (user_id, confidence, location) tuples
        """
        try:
            if frame is None:
                return []
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            print(f"Detected {len(faces)} face(s) in frame")
            
            results = []
            for (x, y, w, h) in faces:
                try:
                    face_roi = gray[y:y+h, x:x+w]
                    face_roi = cv2.resize(face_roi, (100, 100))
                    # Apply histogram equalization for consistency with model
                    face_roi = cv2.equalizeHist(face_roi)
                    encoding = face_roi.flatten()
                    
                    user_id, confidence = self.recognize_face(encoding)
                    # Convert to format expected by main.py (top, right, bottom, left)
                    location = (int(y), int(x+w), int(y+h), int(x))
                    results.append((user_id, confidence, location))
                except Exception as e:
                    print(f"Error processing a face in frame: {e}")
            
            return results
        except Exception as e:
            print(f"Error in recognize_from_frame: {e}")
            return []

# Global recognizer instance
recognizer = FaceRecognizer()
