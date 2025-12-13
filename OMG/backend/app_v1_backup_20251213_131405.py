from flask import Flask, render_template, request, jsonify, session, send_file
from flask_cors import CORS
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from functools import wraps
import os
import json
import hashlib
from datetime import datetime
import threading
from packet_analyzer import PacketAnalyzer
from live_capture import LiveCapture

app = Flask(__name__)
app.secret_key = 'cspro-secret-key-change-in-production'

# CORS configuration with credentials support
CORS(app, supports_credentials=True, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "expose_headers": ["Content-Type"],
        "supports_credentials": True
    }
})

# Session configuration
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Configuration
UPLOAD_FOLDER = 'uploads'
PCAP_FOLDER = 'pcap_files'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PCAP_FOLDER, exist_ok=True)

# In-memory user database (replace with real database in production)
users_db = {
    'admin': {
        'id': 1,
        'username': 'admin',
        'password': hashlib.sha256('admin123'.encode()).hexdigest(),
        'role': 'admin'
    },
    'user': {
        'id': 2,
        'username': 'user',
        'password': hashlib.sha256('user123'.encode()).hexdigest(),
        'role': 'user'
    }
}

# Storage for analysis results
analysis_results = {}
capture_sessions = {}

class User(UserMixin):
    def __init__(self, user_id, username, role):
        self.id = user_id
        self.username = username
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    for username, user_data in users_db.items():
        if user_data['id'] == int(user_id):
            return User(user_data['id'], username, user_data['role'])
    return None

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/test')
def test():
    return render_template('test.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    if username in users_db and users_db[username]['password'] == hashed_password:
        user_data = users_db[username]
        user = User(user_data['id'], username, user_data['role'])
        login_user(user)
        return jsonify({
            'success': True,
            'username': username,
            'role': user_data['role']
        })
    
    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'success': True})

@app.route('/api/current-user', methods=['GET'])
@login_required
def get_current_user():
    return jsonify({
        'username': current_user.username,
        'role': current_user.role
    })

@app.route('/api/upload-pcap', methods=['POST'])
@login_required
def upload_pcap():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.endswith(('.pcap', '.pcapng', '.cap')):
        return jsonify({'error': 'Invalid file format. Please upload a PCAP file'}), 400
    
    # Save file
    filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    # Analyze packet
    try:
        analyzer = PacketAnalyzer(filepath)
        results = analyzer.analyze()
        
        session_id = hashlib.md5(filename.encode()).hexdigest()
        analysis_results[session_id] = {
            'filename': filename,
            'filepath': filepath,
            'timestamp': datetime.now().isoformat(),
            'results': results
        }
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'filename': filename,
            'summary': results['summary']
        })
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/api/analysis/<session_id>', methods=['GET'])
@login_required
def get_analysis(session_id):
    if session_id not in analysis_results:
        return jsonify({'error': 'Session not found'}), 404
    
    return jsonify(analysis_results[session_id]['results'])

@app.route('/api/sessions', methods=['GET'])
@login_required
def get_sessions():
    sessions = []
    for session_id, data in analysis_results.items():
        sessions.append({
            'session_id': session_id,
            'filename': data['filename'],
            'timestamp': data['timestamp'],
            'packet_count': data['results']['summary']['total_packets']
        })
    return jsonify(sessions)

@app.route('/api/capture/interfaces', methods=['GET'])
@login_required
@admin_required
def get_interfaces():
    try:
        from scapy.all import get_if_list, get_if_addr
        interfaces = []
        for iface in get_if_list():
            try:
                addr = get_if_addr(iface)
                interfaces.append({
                    'name': iface,
                    'address': addr if addr != '0.0.0.0' else 'No IP'
                })
            except:
                interfaces.append({
                    'name': iface,
                    'address': 'Unknown'
                })
        return jsonify(interfaces)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/capture/start', methods=['POST'])
@login_required
@admin_required
def start_capture():
    data = request.get_json()
    interface = data.get('interface')
    packet_count = data.get('packet_count', 100)
    
    if not interface:
        return jsonify({'error': 'Interface not specified'}), 400
    
    try:
        session_id = hashlib.md5(f"{interface}{datetime.now()}".encode()).hexdigest()
        output_file = os.path.join(PCAP_FOLDER, f"capture_{session_id}.pcap")
        
        capture = LiveCapture(interface, output_file, packet_count)
        capture_sessions[session_id] = {
            'capture': capture,
            'interface': interface,
            'status': 'running',
            'start_time': datetime.now().isoformat()
        }
        
        # Start capture in background thread
        thread = threading.Thread(target=capture.start)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': f'Capture started on {interface}'
        })
    except Exception as e:
        return jsonify({'error': f'Failed to start capture: {str(e)}'}), 500

@app.route('/api/capture/stop/<session_id>', methods=['POST'])
@login_required
@admin_required
def stop_capture(session_id):
    if session_id not in capture_sessions:
        return jsonify({'error': 'Capture session not found'}), 404
    
    try:
        capture_sessions[session_id]['capture'].stop()
        capture_sessions[session_id]['status'] = 'stopped'
        
        # Analyze the captured file
        output_file = capture_sessions[session_id]['capture'].output_file
        if os.path.exists(output_file):
            analyzer = PacketAnalyzer(output_file)
            results = analyzer.analyze()
            
            analysis_results[session_id] = {
                'filename': os.path.basename(output_file),
                'filepath': output_file,
                'timestamp': datetime.now().isoformat(),
                'results': results
            }
        
        return jsonify({
            'success': True,
            'message': 'Capture stopped',
            'session_id': session_id
        })
    except Exception as e:
        return jsonify({'error': f'Failed to stop capture: {str(e)}'}), 500

@app.route('/api/capture/status/<session_id>', methods=['GET'])
@login_required
@admin_required
def capture_status(session_id):
    if session_id not in capture_sessions:
        return jsonify({'error': 'Capture session not found'}), 404
    
    session = capture_sessions[session_id]
    return jsonify({
        'session_id': session_id,
        'interface': session['interface'],
        'status': session['status'],
        'start_time': session['start_time'],
        'packet_count': session['capture'].get_packet_count()
    })

@app.route('/api/dashboard/stats', methods=['GET'])
@login_required
def dashboard_stats():
    total_packets = sum(data['results']['summary']['total_packets'] 
                       for data in analysis_results.values())
    total_sessions = len(analysis_results)
    
    # Aggregate protocol distribution
    protocol_dist = {}
    for data in analysis_results.values():
        for proto, count in data['results']['protocols'].items():
            protocol_dist[proto] = protocol_dist.get(proto, 0) + count
    
    return jsonify({
        'total_packets': total_packets,
        'total_sessions': total_sessions,
        'active_captures': sum(1 for s in capture_sessions.values() if s['status'] == 'running'),
        'protocol_distribution': protocol_dist
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🔒 CSPRO - Packet Capture & Analysis System")
    print("=" * 60)
    print("\n📋 Default Credentials:")
    print("   Admin - Username: admin, Password: admin123")
    print("   User  - Username: user,  Password: user123")
    print("\n🌐 Server starting on http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
