import cv2
import threading
import os
from dotenv import load_dotenv

load_dotenv()

class Camera:
    def __init__(self):
        self.camera = None
        self.lock = threading.Lock()
        self.is_running = False
    
    def initialize(self):
        """Initialize camera"""
        if self.camera is None:
            camera_index = int(os.getenv('CAMERA_INDEX', 0))
            self.camera = cv2.VideoCapture(camera_index)
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.is_running = True
        return self.camera.isOpened()
    
    def get_frame(self):
        """Get a single frame from camera"""
        with self.lock:
            if self.camera is None or not self.camera.isOpened():
                self.initialize()
            
            success, frame = self.camera.read()
            if success:
                return frame
            return None
    
    def generate_frames(self):
        """Generate frames for streaming"""
        while self.is_running:
            frame = self.get_frame()
            if frame is not None:
                ret, buffer = cv2.imencode('.jpg', frame)
                if ret:
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
    
    def release(self):
        """Release camera resources"""
        self.is_running = False
        if self.camera is not None:
            self.camera.release()
            self.camera = None

# Global camera instance
camera = Camera()
