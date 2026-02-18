from flask import Flask, Response, jsonify, request, send_from_directory
from flask_cors import CORS
import cv2
import time
import os
from dotenv import load_dotenv

from device.camera import camera
from device.face_recognition_opencv import recognizer
from device.attendance import attendance_manager
from device.latency_test import latency_tester
from device.utils.db_manager import DatabaseManager
from device.sync import sync_service

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='../dashboard')
CORS(app)

db = DatabaseManager()

@app.route('/')
def index():
    """Redirect to dashboard"""
    return send_from_directory('../dashboard/pages', 'dashboard.html')

@app.route('/dashboard')
def dashboard():
    """Serve the dashboard page"""
    return send_from_directory('../dashboard/pages', 'dashboard.html')

@app.route('/recognition')
def recognition():
    """Serve the recognition page"""
    return send_from_directory('../dashboard/pages', 'recognition.html')

@app.route('/register')
def register_page():
    """Serve the registration page"""
    return send_from_directory('../dashboard/pages', 'register.html')

@app.route('/attendance')
def attendance():
    """Serve the attendance logs page"""
    return send_from_directory('../dashboard/pages', 'attendance.html')

@app.route('/analytics')
def analytics():
    """Serve the analytics page"""
    return send_from_directory('../dashboard/pages', 'analytics.html')

@app.route('/settings')
def settings():
    """Serve the settings page"""
    return send_from_directory('../dashboard/pages', 'settings.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory('../dashboard', path)

@app.route('/api/video_feed')
def video_feed():
    """Video streaming route"""
    camera.initialize()
    return Response(camera.generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/recognize', methods=['POST'])
def recognize():
    """
    Perform face recognition on current frame
    This is LOCAL inference - no data sent to cloud
    """
    # Measure local inference latency
    def perform_recognition():
        frame = camera.get_frame()
        if frame is None:
            return None
        
        results = recognizer.recognize_from_frame(frame)
        return results
    
    try:
        duration_ms, results = latency_tester.measure_local_inference(perform_recognition)
        
        if results is None:
            return jsonify({'error': 'Failed to capture frame'}), 500
        
        # Process recognition results
        recognized_users = []
        faces_detected = len(results)
        faces_recognized = 0
        
        for user_id, confidence, location in results:
            if user_id is not None and confidence > 0.4:  # Slightly lowered threshold for LBPH with normalization
                # Mark attendance (only once per day)
                was_marked = attendance_manager.mark_attendance(user_id)
                
                # Get user details
                user = db.get_user(user_id)
                
                if user:
                    recognized_users.append({
                        'user_id': user_id,
                        'name': user[1],
                        'email': user[2],
                        'confidence': round(float(confidence) * 100, 2),
                        'attendance_marked': was_marked,
                        'location': location
                    })
                    faces_recognized += 1
        
        # Simulate cloud inference for comparison
        cloud_duration_ms = latency_tester.simulate_cloud_inference()
        
        # Prepare response with detailed status
        response_data = {
            'recognized_users': recognized_users,
            'faces_detected': faces_detected,
            'faces_recognized': faces_recognized,
            'latency': {
                'local_ms': round(duration_ms, 2),
                'cloud_ms': round(cloud_duration_ms, 2),
                'speedup': round(cloud_duration_ms / duration_ms, 2) if duration_ms > 0 else 0
            }
        }
        
        # Add status message for better UX
        if faces_detected == 0:
            response_data['message'] = 'No faces detected in the frame'
            response_data['status'] = 'no_face'
        elif faces_recognized == 0:
            response_data['message'] = f'{faces_detected} face(s) detected but not recognized. Please register first.'
            response_data['status'] = 'not_recognized'
        else:
            response_data['message'] = f'Successfully recognized {faces_recognized} user(s)'
            response_data['status'] = 'success'
        
        print(f"Recognition complete: {faces_detected} detected, {faces_recognized} recognized")
        
        return jsonify(response_data)
    except Exception as e:
        print(f"Server error during recognition: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/register', methods=['POST'])
def register_user():
    """
    Register a new user with face encoding
    Face encoding is stored LOCALLY only
    """
    data = request.json
    name = data.get('name')
    email = data.get('email')
    
    if not name or not email:
        return jsonify({'error': 'Name and email are required'}), 400
    
    # Capture current frame
    frame = camera.get_frame()
    if frame is None:
        return jsonify({'error': 'Failed to capture frame'}), 500
    
    # Generate face encoding
    encoding = recognizer.encode_face(frame)
    if encoding is None:
        return jsonify({'error': 'No face detected in frame'}), 400
    
    # First add user to database
    user_id = db.add_user(name, email, '')
    if user_id is None:
        return jsonify({'error': 'Email already exists'}), 400
    
    # Register face (saves encoding locally - NEVER sent to cloud)
    success = recognizer.register_face(user_id, frame)
    if not success:
        return jsonify({'error': 'Failed to register face'}), 500
    
    return jsonify({
        'success': True,
        'user_id': user_id,
        'message': 'User registered successfully. Face encoding stored locally.'
    })

@app.route('/api/attendance/recent', methods=['GET'])
def get_recent_attendance():
    """Get recent attendance records"""
    limit = request.args.get('limit', 100, type=int)
    records = attendance_manager.get_recent_attendance(limit)
    return jsonify(records)

@app.route('/api/attendance/today', methods=['GET'])
def get_today_count():
    """Get today's attendance count"""
    count = attendance_manager.get_today_count()
    return jsonify({'count': count})

@app.route('/api/users', methods=['GET'])
def get_users():
    """Get all registered users"""
    users = db.get_all_users()
    formatted_users = []
    for user in users:
        formatted_users.append({
            'id': user[0],
            'name': user[1],
            'email': user[2],
            'created_at': user[3]
        })
    return jsonify(formatted_users)

@app.route('/api/latency/stats', methods=['GET'])
def get_latency_stats():
    """Get latency statistics for comparison"""
    stats = latency_tester.get_statistics()
    return jsonify(stats)

@app.route('/api/latency/logs', methods=['GET'])
def get_latency_logs():
    """Get recent latency logs"""
    limit = request.args.get('limit', 50, type=int)
    logs = latency_tester.get_recent_logs(limit)
    return jsonify(logs)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'device_id': os.getenv('DEVICE_ID', 'edge_device_001'),
        'camera_active': camera.is_running,
        'known_faces': len(recognizer.known_encodings),
        'sync_enabled': sync_service.get_status()['enabled']
    })

@app.route('/api/sync/status', methods=['GET'])
def get_sync_status():
    """Get cloud sync status"""
    return jsonify(sync_service.get_status())

@app.route('/api/sync/now', methods=['POST'])
def trigger_sync():
    """Manually trigger sync to cloud"""
    try:
        result = sync_service.sync_now()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("PRIVACY-FOCUSED EDGE COMPUTING ATTENDANCE SYSTEM")
    print("=" * 60)
    print("Local face recognition is ACTIVE on this device")
    print("Face encodings stored LOCALLY (never sent to cloud)")
    print("Only attendance logs (ID + Timestamp) sync to cloud")
    print("=" * 60)
    flask_port = int(os.getenv('FLASK_PORT', 5000))
    print(f"Device ID: {os.getenv('DEVICE_ID', 'edge_device_001')}")
    print(f"Dashboard: http://localhost:{flask_port}")
    print("=" * 60)
    
    # Initialize camera
    camera.initialize()
    
    # Start background sync service
    sync_service.start()
    
    # Run Flask app
    try:
        app.run(host='0.0.0.0', port=flask_port, debug=True, threaded=True, use_reloader=False)
    finally:
        # Cleanup on shutdown
        sync_service.stop()
        camera.release()

