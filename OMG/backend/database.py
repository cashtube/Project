"""
Database module for CSPRO
Simple SQLite database for persistent storage
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional
from contextlib import contextmanager

class Database:
    """Simple database handler for CSPRO"""
    
    def __init__(self, db_path: str = 'cspro.db'):
        self.db_path = db_path
        self.init_db()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def init_db(self):
        """Initialize database tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    filepath TEXT NOT NULL,
                    user_id INTEGER,
                    analysis_data TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # Capture sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS capture_sessions (
                    id TEXT PRIMARY KEY,
                    interface TEXT NOT NULL,
                    user_id INTEGER,
                    status TEXT NOT NULL,
                    packet_count INTEGER DEFAULT 0,
                    output_file TEXT,
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    stopped_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''')
            
            # Packets table (indexed for fast retrieval)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS packets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    packet_number INTEGER NOT NULL,
                    timestamp REAL NOT NULL,
                    protocol TEXT,
                    source TEXT,
                    destination TEXT,
                    length INTEGER,
                    info TEXT,
                    hex_dump TEXT,
                    json_data TEXT,
                    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
                )
            ''')
            
            # Create indexes for fast filtering
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_packets_session ON packets(session_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_packets_protocol ON packets(protocol)')
            
            conn.commit()

    def save_packets(self, session_id: str, packets: List[Dict]):
        """Save a batch of packets to the database"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany('''
                INSERT INTO packets 
                (session_id, packet_number, timestamp, protocol, source, destination, length, info, hex_dump, json_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', [
                (
                    session_id,
                    p['number'],
                    p['time'],
                    p.get('protocol', 'Unknown'),
                    p.get('src', ''),
                    p.get('dst', ''),
                    p['length'],
                    p.get('info', ''),
                    p.get('hex_dump', ''),
                    json.dumps(p)
                ) for p in packets
            ])

    def get_session_packets(self, session_id: str, page: int = 1, limit: int = 50, filter_protocol: str = None) -> Dict:
        """Get paginated packets for a session"""
        offset = (page - 1) * limit
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            query = 'SELECT * FROM packets WHERE session_id = ?'
            params = [session_id]
            
            if filter_protocol:
                query += ' AND protocol = ?'
                params.append(filter_protocol)
                
            # Get total count first
            count_query = query.replace('SELECT *', 'SELECT COUNT(*)')
            cursor.execute(count_query, params)
            total_packets = cursor.fetchone()[0]
            
            # Get data
            query += ' ORDER BY packet_number ASC LIMIT ? OFFSET ?'
            params.extend([limit, offset])
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            packets = []
            for row in rows:
                p = dict(row)
                # Parse JSON data back if needed, or use columns
                packets.append({
                    'number': p['packet_number'],
                    'time': p['timestamp'],
                    'protocol': p['protocol'],
                    'src': p['source'],
                    'dst': p['destination'],
                    'length': p['length'],
                    'info': p['info'],
                    'hex_dump': p['hex_dump']
                })
            
            return {
                'packets': packets,
                'total': total_packets,
                'page': page,
                'pages': (total_packets + limit - 1) // limit
            }
    
    def add_user(self, username: str, password_hash: str, role: str) -> int:
        """Add a new user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                (username, password_hash, role)
            )
            return cursor.lastrowid
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def save_session(self, session_id: str, filename: str, filepath: str, 
                    analysis_data: Dict, user_id: int = None):
        """Save analysis session"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO sessions 
                (id, filename, filepath, user_id, analysis_data)
                VALUES (?, ?, ?, ?, ?)
            ''', (session_id, filename, filepath, user_id, json.dumps(analysis_data)))
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM sessions WHERE id = ?', (session_id,))
            row = cursor.fetchone()
            if row:
                data = dict(row)
                data['analysis_data'] = json.loads(data['analysis_data'])
                return data
            return None
    
    def get_all_sessions(self) -> List[Dict]:
        """Get all sessions"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM sessions ORDER BY created_at DESC')
            return [dict(row) for row in cursor.fetchall()]
    
    def save_capture_session(self, session_id: str, interface: str, 
                            status: str, user_id: int = None):
        """Save capture session"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO capture_sessions 
                (id, interface, user_id, status)
                VALUES (?, ?, ?, ?)
            ''', (session_id, interface, user_id, status))
    
    def update_capture_session(self, session_id: str, **kwargs):
        """Update capture session"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            set_clause = ', '.join(f'{k} = ?' for k in kwargs.keys())
            values = list(kwargs.values()) + [session_id]
            cursor.execute(
                f'UPDATE capture_sessions SET {set_clause} WHERE id = ?',
                values
            )
    
    def get_capture_session(self, session_id: str) -> Optional[Dict]:
        """Get capture session by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM capture_sessions WHERE id = ?', (session_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_statistics(self) -> Dict:
        """Get overall statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total sessions
            cursor.execute('SELECT COUNT(*) as count FROM sessions')
            total_sessions = cursor.fetchone()['count']
            
            # Active captures
            cursor.execute("SELECT COUNT(*) as count FROM capture_sessions WHERE status = 'running'")
            active_captures = cursor.fetchone()['count']
            
            return {
                'total_sessions': total_sessions,
                'active_captures': active_captures
            }
