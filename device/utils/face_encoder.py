import pickle
import os
import numpy as np

class FaceEncoder:
    def __init__(self, encodings_dir='device/embeddings'):
        self.encodings_dir = encodings_dir
        os.makedirs(encodings_dir, exist_ok=True)
    
    def save_encoding(self, user_id, encoding):
        """Save face encoding to local file (NEVER sent to cloud)"""
        filepath = os.path.join(self.encodings_dir, f'user_{user_id}.pkl')
        with open(filepath, 'wb') as f:
            pickle.dump(encoding, f)
        return filepath
    
    def load_encoding(self, user_id):
        """Load face encoding from local file"""
        filepath = os.path.join(self.encodings_dir, f'user_{user_id}.pkl')
        if not os.path.exists(filepath):
            return None
        with open(filepath, 'rb') as f:
            return pickle.load(f)
    
    def load_all_encodings(self):
        """Load all face encodings with their user IDs"""
        encodings = []
        user_ids = []
        
        for filename in os.listdir(self.encodings_dir):
            if filename.endswith('.pkl'):
                user_id = int(filename.replace('user_', '').replace('.pkl', ''))
                encoding = self.load_encoding(user_id)
                if encoding is not None:
                    encodings.append(encoding)
                    user_ids.append(user_id)
        
        return encodings, user_ids
    
    def delete_encoding(self, user_id):
        """Delete face encoding file"""
        filepath = os.path.join(self.encodings_dir, f'user_{user_id}.pkl')
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False
