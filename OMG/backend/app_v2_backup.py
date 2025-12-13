"""
CSPRO - Advanced Network Packet Capture & Analysis System
Refactored version with modular architecture and advanced features
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from functools import wraps
import os
import hashlib
from datetime import datetime
import threading
from typing import Dict, Any

# Import modules
from config import config
from database import Database
from auth import AuthManager, User
from packet_analyzer import PacketAnalyzer
from live_capture import LiveCapture

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(config)

# CORS configuration
CORS(app, supports_credentials=True, resources={
    r"/api/*": {
        "origins": config.CORS_ORIGINS,
        "methods": config.CORS_METHODS,
        "allow_headers": config.CORS_HEADERS,
        "supports_credentials": True
    }
})

# Create directories
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(config.PCAP_FOLDER, exist_ok=True)

# Initialize database and auth
db = Database(config.DATABASE_PATH)
auth_manager = AuthManager(db)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# In-memory capture sessions (could be moved to DB)
capture_sessions = {}

@login_manager.user_loader
def load_user(user_id: str) -> User:
    """Load user by ID"""
    # Simple implementation - in production, query from database
    user_data = db.get_user_by_id(int(user_id)) if hasattr(db, 'get_user_by_id') else None
    return user_data

def admin_required(f):
    """Decorator for admin-only routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

def validate_pcap_file(filename: str) -> bool:
    """Validate PCAP file extension"""
    return any(filename.endswith(ext) for ext in config.ALLOWED_EXTENSIONS)

# ============================================
# ROUTES - Pages
# ============================================

@app.route('/')
def index():
    """Main application page"""
    return render_template('index.html')

@app.route('/test')
def test():
    """Test login page"""
    return render_template('test.html')

# ============================================
# ROUTES - Authentication
# ============================================

@app.route('/api/login', methods=['POST'])
def login():
    """User login endpoint"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'success': False, 'error': 'Missing credentials'}), 400
    
    user = auth_manager.authenticate(username, password)
    
    if user:
        login_user(user)
        return jsonify({
            'success': True,
            'username': user.username,
            'role': user.role
        })
    
    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    """User logout endpoint"""
    logout_user()
    return jsonify({'success': True})

@app.route('/api/current-user', methods=['GET'])
@login_required
def get_current_user():
    """Get current authenticated user"""
    return jsonify({
        'username': current_user.username,
        'role': current_user.role
    })

# ============================================
# ROUTES - PCAP Analysis
# ============================================

@app.route('/api/upload-pcap', methods=['POST'])
@login_required
def upload_pcap():
    """Upload and analyze PCAP file"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not validate_pcap_file(file.filename):
        return jsonify({'error': 'Invalid file format. Allowed: .pcap, .pcapng, .cap'}), 400
    
    try:
        # Save file
        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
        filepath = os.path.join(config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Analyze packet
        analyzer = PacketAnalyzer(filepath)
        results = analyzer.analyze()
        
        # Generate session ID
        session_id = hashlib.md5(filename.encode()).hexdigest()
        
        # Save to database
        db.save_session(
            session_id=session_id,
            filename=filename,
            filepath=filepath,
            analysis_data=results,
            user_id=current_user.id
        )
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'filename': filename,
            'summary': results['summary']
        })
        
    except Exception as e:
        app.logger.error(f"Analysis failed: {str(e)}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/api/analysis/<session_id>', methods=['GET'])
@login_required
def get_analysis(session_id: str):
    """Get analysis results for a session"""
    session = db.get_session(session_id)
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    return jsonify(session['analysis_data'])

@app.route('/api/sessions', methods=['GET'])
@login_required
def get_sessions():
    """Get all analysis sessions"""
    sessions = db.get_all_sessions()
    
    result = []
    for session in sessions:
        analysis_data = session.get('analysis_data')
        if isinstance(analysis_data, str):
            import json
            analysis_data = json.loads(analysis_data)
        
        result.append({
            'session_id': session['id'],
            'filename': session['filename'],
            'timestamp': session['created_at'],
            'packet_count': analysis_data.get('summary', {}).get('total_packets', 0)
        })
    
    return jsonify(result)

@app.route('/api/export/<session_id>', methods=['GET'])
@login_required
def export_session(session_id: str):
    """Export session as JSON"""
    session = db.get_session(session_id)
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    # Return as downloadable JSON
    return jsonify(session['analysis_data'])

# ============================================
# ROUTES - Live Capture
# ============================================

@app.route('/api/capture/interfaces', methods=['GET'])
@login_required
@admin_required
def get_interfaces():
    """Get available network interfaces"""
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
    """Start live packet capture"""
    data = request.get_json()
    interface = data.get('interface')
    packet_count = min(data.get('packet_count', config.DEFAULT_PACKET_COUNT), config.MAX_PACKET_COUNT)
    
    if not interface:
        return jsonify({'error': 'Interface not specified'}), 400
    
    try:
        session_id = hashlib.md5(f"{interface}{datetime.now()}".encode()).hexdigest()
        output_file = os.path.join(config.PCAP_FOLDER, f"capture_{session_id}.pcap")
        
        # Create capture instance
        capture = LiveCapture(interface, output_file, packet_count)
        
        # Save to database
        db.save_capture_session(
            session_id=session_id,
            interface=interface,
            status='running',
            user_id=current_user.id
        )
        
        # Store in memory for quick access
        capture_sessions[session_id] = {
            'capture': capture,
            'interface': interface,
            'status': 'running',
            'start_time': datetime.now().isoformat()
        }
        
        # Start capture in background
        thread = threading.Thread(target=capture.start)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': f'Capture started on {interface}'
        })
        
    except Exception as e:
        app.logger.error(f"Capture failed: {str(e)}")
        return jsonify({'error': f'Failed to start capture: {str(e)}'}), 500

@app.route('/api/capture/stop/<session_id>', methods=['POST'])
@login_required
@admin_required
def stop_capture(session_id: str):
    """Stop live packet capture"""
    if session_id not in capture_sessions:
        return jsonify({'error': 'Capture session not found'}), 404
    
    try:
        # Stop capture
        capture_sessions[session_id]['capture'].stop()
        capture_sessions[session_id]['status'] = 'stopped'
        
        # Update database
        db.update_capture_session(
            session_id=session_id,
            status='stopped',
            stopped_at=datetime.now().isoformat()
        )
        
        # Analyze captured file
        output_file = capture_sessions[session_id]['capture'].output_file
        
        if os.path.exists(output_file):
            analyzer = PacketAnalyzer(output_file)
            results = analyzer.analyze()
            
            # Save analysis
            db.save_session(
                session_id=session_id,
                filename=os.path.basename(output_file),
                filepath=output_file,
                analysis_data=results,
                user_id=current_user.id
            )
        
        return jsonify({
            'success': True,
            'message': 'Capture stopped',
            'session_id': session_id
        })
        
    except Exception as e:
        app.logger.error(f"Stop capture failed: {str(e)}")
        return jsonify({'error': f'Failed to stop capture: {str(e)}'}), 500

@app.route('/api/capture/status/<session_id>', methods=['GET'])
@login_required
@admin_required
def capture_status(session_id: str):
    """Get capture session status"""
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

# ============================================
# ROUTES - Dashboard
# ============================================

@app.route('/api/dashboard/stats', methods=['GET'])
@login_required
def dashboard_stats():
    """Get dashboard statistics"""
    try:
        # Get all sessions
        sessions = db.get_all_sessions()
        
        total_packets = 0
        protocol_dist = {}
        
        for session in sessions:
            analysis_data = session.get('analysis_data')
            if isinstance(analysis_data, str):
                import json
                analysis_data = json.loads(analysis_data)
            
            # Aggregate packets
            total_packets += analysis_data.get('summary', {}).get('total_packets', 0)
            
            # Aggregate protocols
            for proto, count in analysis_data.get('protocols', {}).items():
                protocol_dist[proto] = protocol_dist.get(proto, 0) + count
        
        # Get database stats
        db_stats = db.get_statistics()
        
        return jsonify({
            'total_packets': total_packets,
            'total_sessions': db_stats['total_sessions'],
            'active_captures': db_stats['active_captures'],
            'protocol_distribution': protocol_dist
        })
        
    except Exception as e:
        app.logger.error(f"Dashboard stats failed: {str(e)}")
        return jsonify({
            'total_packets': 0,
            'total_sessions': 0,
            'active_captures': 0,
            'protocol_distribution': {}
        })

# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    app.logger.error(f"Internal error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

# ============================================
# MAIN
# ============================================

if __name__ == '__main__':
    print("=" * 60)
    print("🔒 CSPRO - Advanced Packet Capture & Analysis System")
    print("=" * 60)
    print("\n📋 Default Credentials:")
    print("   Admin - Username: admin, Password: admin123")
    print("   User  - Username: user,  Password: user123")
    print("\n🌐 Server starting on http://localhost:5000")
    print("=" * 60)
    
    app.run(
        debug=config.DEBUG,
        host='0.0.0.0',
        port=5000
    )
