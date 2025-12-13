"""
CSPRO - Advanced Network Packet Capture & Analysis System
Unified version with all features merged
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from functools import wraps
import os
import json
import hashlib
from datetime import datetime, timedelta
import threading

# Try to import optional database module
try:
    from database import Database
    from auth import AuthManager
    USE_DATABASE = True
except ImportError:
    USE_DATABASE = False
    print("⚠️  Database module not found, using in-memory storage")

from packet_analyzer import PacketAnalyzer
from live_capture import EnhancedLiveCapture as LiveCapture

# Initialize Flask app
# Correctly locate frontend assets from backend directory
TEMPLATE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend', 'templates'))
STATIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static'))

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
app.secret_key = os.environ.get('SECRET_KEY', 'cspro-secret-key-change-in-production')

# CORS configuration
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
app.config['SESSION_COOKIE_SECURE'] = False  # Set True in production with HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=1)

# Configuration
UPLOAD_FOLDER = 'uploads'
PCAP_FOLDER = 'pcap_files'
MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PCAP_FOLDER, exist_ok=True)

# Initialize storage
if USE_DATABASE:
    db = Database('cspro.db')
    auth_manager = AuthManager(db)
else:
    # In-memory storage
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
    analysis_results = {}

capture_sessions = {}

# User class
class User(UserMixin):
    def __init__(self, user_id, username, role):
        self.id = user_id
        self.username = username
        self.role = role

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    if USE_DATABASE:
        # Database implementation
        return None  # Implement if needed
    else:
        for username, user_data in users_db.items():
            if user_data['id'] == int(user_id):
                return User(user_data['id'], username, user_data['role'])
    return None

def admin_required(f):
    """Decorator for admin-only routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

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
    
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    if USE_DATABASE:
        user = auth_manager.authenticate(username, password)
        if user:
            login_user(user)
            return jsonify({
                'success': True,
                'username': user.username,
                'role': user.role
            })
    else:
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

from packet_analyzer_streaming import StreamingPacketAnalyzer

@app.route('/api/upload-pcap', methods=['POST'])
@login_required
def upload_pcap():
    """Upload and analyze PCAP file"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.endswith(('.pcap', '.pcapng', '.cap')):
        return jsonify({'error': 'Invalid file format. Allowed: .pcap, .pcapng, .cap'}), 400
    
    try:
        # Save file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Generate session ID first
        session_id = hashlib.md5(filename.encode()).hexdigest()
        
        # Analyze packet streaming way
        if USE_DATABASE:
            analyzer = StreamingPacketAnalyzer(filepath)
            # This saves directly to DB in batches
            results = analyzer.analyze_and_save(db, session_id, current_user.id, filename)
        else:
            # Fallback for no DB (less capable)
            from packet_analyzer import PacketAnalyzer
            analyzer = PacketAnalyzer(filepath)
            results = analyzer.analyze()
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
        app.logger.error(f"Analysis failed: {str(e)}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/api/analysis/<session_id>', methods=['GET'])
@login_required
def get_analysis(session_id):
    """Get analysis results for a session"""
    if USE_DATABASE:
        session = db.get_session(session_id)
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        return jsonify(session['analysis_data'])
    else:
        if session_id not in analysis_results:
            return jsonify({'error': 'Session not found'}), 404
        return jsonify(analysis_results[session_id]['results'])

@app.route('/api/analysis/<session_id>/packets', methods=['GET'])
@login_required
def get_session_packets(session_id):
    """Get paginated packets for a session"""
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 50))
    protocol = request.args.get('protocol')
    
    if USE_DATABASE:
        data = db.get_session_packets(session_id, page, limit, protocol)
        return jsonify(data)
    else:
        return jsonify({'error': 'Pagination requires database usage'}), 400

@app.route('/api/sessions', methods=['GET'])
@login_required
def get_sessions():
    """Get all analysis sessions"""
    if USE_DATABASE:
        sessions = db.get_all_sessions()
        result = []
        for session in sessions:
            analysis_data = session.get('analysis_data')
            if isinstance(analysis_data, str):
                analysis_data = json.loads(analysis_data)
            result.append({
                'session_id': session['id'],
                'filename': session['filename'],
                'timestamp': session['created_at'],
                'packet_count': analysis_data.get('summary', {}).get('total_packets', 0)
            })
        return jsonify(result)
    else:
        sessions = []
        for session_id, data in analysis_results.items():
            sessions.append({
                'session_id': session_id,
                'filename': data['filename'],
                'timestamp': data['timestamp'],
                'packet_count': data['results']['summary']['total_packets']
            })
        return jsonify(sessions)

@app.route('/api/sessions/<session_id>', methods=['DELETE'])
@login_required
def delete_session(session_id):
    """Delete an analysis session"""
    try:
        if USE_DATABASE:
            session = db.get_session(session_id)
            if not session:
                return jsonify({'error': 'Session not found'}), 404
            filepath = session['filepath']
            # Delete from database (implement in database.py if needed)
        else:
            if session_id not in analysis_results:
                return jsonify({'error': 'Session not found'}), 404
            filepath = analysis_results[session_id]['filepath']
            del analysis_results[session_id]
        
        # Delete file
        if os.path.exists(filepath):
            os.remove(filepath)
        
        return jsonify({
            'success': True,
            'message': 'Session deleted successfully'
        })
    except Exception as e:
        return jsonify({'error': f'Failed to delete session: {str(e)}'}), 500

@app.route('/api/export/<session_id>', methods=['GET'])
@login_required
def export_session(session_id):
    """Export session as JSON"""
    if USE_DATABASE:
        session = db.get_session(session_id)
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        return jsonify(session['analysis_data'])
    else:
        if session_id not in analysis_results:
            return jsonify({'error': 'Session not found'}), 404
        return jsonify(analysis_results[session_id]['results'])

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
        from scapy.arch.windows import get_windows_if_list
        
        interfaces = []
        
        # Try Windows specific first
        try:
            win_ifaces = get_windows_if_list()
            for i in win_ifaces:
                interfaces.append({
                    'name': i['name'],
                    'description': i['description'],
                    'address': i['ips'][0] if i['ips'] else 'No IP'
                })
            if interfaces:
                return jsonify(interfaces)
        except ImportError:
            pass # Not on Windows or import failed
        except Exception:
            pass # Windows method failed fallback
            
        # Fallback to standard method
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
        app.logger.error(f"Interface fetch error: {str(e)}")
        # Return at least a loopback to allow testing
        return jsonify([{'name': 'Loopback', 'address': '127.0.0.1'}])

@app.route('/api/capture/start', methods=['POST'])
@login_required
@admin_required
def start_capture():
    """Start live packet capture"""
    data = request.get_json()
    selectedInterface = data.get('interface')
    packet_count = min(data.get('packet_count', 100), 10000)
    
    if not selectedInterface:
        return jsonify({'error': 'Interface not specified'}), 400
    
    try:
        session_id = hashlib.md5(f"{selectedInterface}{datetime.now()}".encode()).hexdigest()
        output_file = os.path.join(PCAP_FOLDER, f"capture_{session_id}.pcap")
        
        # Create capture instance
        capture = LiveCapture(selectedInterface, output_file, packet_count)
        
        # Store in memory
        capture_sessions[session_id] = {
            'capture': capture,
            'interface': selectedInterface,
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
            'message': f'Capture started on {selectedInterface}'
        })
        
    except Exception as e:
        app.logger.error(f"Capture failed: {str(e)}")
        return jsonify({'error': f'Failed to start capture: {str(e)}'}), 500

@app.route('/api/capture/stop/<session_id>', methods=['POST'])
@login_required
@admin_required
def stop_capture(session_id):
    """Stop live packet capture"""
    if session_id not in capture_sessions:
        return jsonify({'error': 'Capture session not found'}), 404
    
    try:
        # Stop capture
        capture_sessions[session_id]['capture'].stop()
        capture_sessions[session_id]['status'] = 'stopped'
        
        # Analyze captured file
        output_file = capture_sessions[session_id]['capture'].output_file
        
        if os.path.exists(output_file):
            analyzer = PacketAnalyzer(output_file)
            results = analyzer.analyze()
            
            # Save analysis
            if USE_DATABASE:
                db.save_session(
                    session_id=session_id,
                    filename=os.path.basename(output_file),
                    filepath=output_file,
                    analysis_data=results,
                    user_id=current_user.id
                )
            else:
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
        app.logger.error(f"Stop capture failed: {str(e)}")
        return jsonify({'error': f'Failed to stop capture: {str(e)}'}), 500

@app.route('/api/capture/status/<session_id>', methods=['GET'])
@login_required
@admin_required
def capture_status(session_id):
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

@app.route('/api/capture/packets/<session_id>', methods=['GET'])
@login_required
@admin_required
def get_capture_packets(session_id):
    """Get recent packets from live capture"""
    if session_id not in capture_sessions:
        return jsonify({'error': 'Capture session not found'}), 404
    
    try:
        count = int(request.args.get('count', 50))
        capture = capture_sessions[session_id]['capture']
        packets = capture.get_recent_packets(count)
        
        return jsonify({
            'success': True,
            'packets': packets,
            'total_count': capture.get_packet_count()
        })
    except Exception as e:
        return jsonify({'error': f'Failed to get packets: {str(e)}'}), 500

@app.route('/api/capture/packet/<session_id>/<int:packet_num>', methods=['GET'])
@login_required
@admin_required
def get_capture_packet(session_id, packet_num):
    """Get specific packet from live capture"""
    if session_id not in capture_sessions:
        return jsonify({'error': 'Capture session not found'}), 404
    
    try:
        capture = capture_sessions[session_id]['capture']
        packet = capture.get_packet_by_number(packet_num)
        
        if packet:
            return jsonify({
                'success': True,
                'packet': packet
            })
        else:
            return jsonify({'error': 'Packet not found'}), 404
    except Exception as e:
        return jsonify({'error': f'Failed to get packet: {str(e)}'}), 500

@app.route('/api/capture/statistics/<session_id>', methods=['GET'])
@login_required
@admin_required
def get_capture_statistics(session_id):
    """Get detailed capture statistics"""
    if session_id not in capture_sessions:
        return jsonify({'error': 'Capture session not found'}), 404
    
    try:
        capture = capture_sessions[session_id]['capture']
        stats = capture.get_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'error': f'Failed to get statistics: {str(e)}'}), 500

# ============================================
# ROUTES - Dashboard
# ============================================

@app.route('/api/dashboard/stats', methods=['GET'])
@login_required
def dashboard_stats():
    """Get dashboard statistics"""
    try:
        if USE_DATABASE:
            sessions = db.get_all_sessions()
            total_packets = 0
            protocol_dist = {}
            
            for session in sessions:
                analysis_data = session.get('analysis_data')
                if isinstance(analysis_data, str):
                    analysis_data = json.loads(analysis_data)
                total_packets += analysis_data.get('summary', {}).get('total_packets', 0)
                for proto, count in analysis_data.get('protocols', {}).items():
                    protocol_dist[proto] = protocol_dist.get(proto, 0) + count
            
            db_stats = db.get_statistics()
            return jsonify({
                'total_packets': total_packets,
                'total_sessions': db_stats['total_sessions'],
                'active_captures': db_stats['active_captures'],
                'protocol_distribution': protocol_dist
            })
        else:
            total_packets = sum(data['results']['summary']['total_packets'] 
                               for data in analysis_results.values())
            total_sessions = len(analysis_results)
            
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
    print(f"\n📦 Storage: {'Database (SQLite)' if USE_DATABASE else 'In-Memory'}")
    print("\n📋 Default Credentials:")
    print("   Admin - Username: admin, Password: admin123")
    print("   User  - Username: user,  Password: user123")
    print("\n🌐 Server starting on http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
