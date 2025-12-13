# 🔒 CSPRO - Network Packet Capture & Analysis System

A professional web-based packet capture and deep inspection tool with role-based access control.

![CSPRO](https://img.shields.io/badge/CSPRO-v1.0-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

### 🔐 Role-Based Access Control
- **Admin Role**: Full access to live packet capture and all analysis features
- **User Role**: Access to dashboard visualization and uploaded PCAP analysis
- Secure authentication with session management

### 📡 Live Packet Capture (Admin Only)
- Real-time network traffic capture
- Network interface selection
- Configurable packet count limits
- Live capture status monitoring
- Automatic PCAP file generation

### 🔍 Deep Packet Inspection
- **Protocol Analysis**: TCP, UDP, ICMP, ARP, DNS, HTTP/HTTPS detection
- **Packet Details**: Full packet information with hex dump viewer
- **Network Conversations**: Track bidirectional traffic flows
- **Statistics**: Top sources, destinations, and ports
- **Timeline Visualization**: Packet capture timeline

### 📊 Interactive Dashboard
- Real-time statistics
- Protocol distribution charts
- Session management
- Recent activity tracking

### 🎨 Modern UI/UX
- Dark theme with glassmorphism effects
- Smooth animations and transitions
- Responsive design
- Professional color palette
- Interactive visualizations

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Administrator/root privileges (for packet capture)
- Network adapter access

### Installation

1. **Install Python Dependencies**
```bash
pip install -r requirements.txt
```

2. **Install Wireshark/TShark** (Required for PyShark)
   - **Windows**: Download and install [Wireshark](https://www.wireshark.org/download.html)
   - **Linux**: `sudo apt-get install tshark`
   - **macOS**: `brew install wireshark`

3. **Run the Application**
```bash
# Run as administrator/root for packet capture
python app.py
```

4. **Access the Application**
   - Open browser: http://localhost:5000
   - Login with demo credentials

## 🔑 Default Credentials

| Role  | Username | Password   |
|-------|----------|------------|
| Admin | admin    | admin123   |
| User  | user     | user123    |

**⚠️ IMPORTANT**: Change these credentials in production!

## 📖 Usage Guide

### For Administrators

1. **Live Packet Capture**
   - Navigate to "Live Capture" tab
   - Select network interface
   - Set packet count limit
   - Click "Start Capture"
   - Monitor real-time packet collection
   - Stop capture when complete

2. **Upload PCAP Files**
   - Go to Dashboard
   - Click "Select File" in upload section
   - Choose .pcap, .pcapng, or .cap file
   - Wait for automatic analysis
   - View results in Analysis tab

### For Users

1. **View Dashboard**
   - See overall statistics
   - View protocol distribution
   - Check recent activity

2. **Analyze Sessions**
   - Navigate to "Analysis" tab
   - Select session from dropdown
   - Click "Load Analysis"
   - Explore different tabs:
     - **Overview**: Summary and protocol breakdown
     - **Packets**: Detailed packet list with hex dumps
     - **Conversations**: Network flow analysis
     - **Statistics**: Top talkers and ports

## 🛠️ Technology Stack

### Backend
- **Flask**: Web framework
- **Scapy**: Packet manipulation and capture
- **PyShark**: Advanced packet parsing
- **dpkt**: Fast packet parsing
- **Flask-Login**: Authentication management

### Frontend
- **HTML5**: Semantic structure
- **CSS3**: Modern styling with custom properties
- **Vanilla JavaScript**: No framework dependencies
- **Canvas API**: Chart rendering

## 📁 Project Structure

```
CSPRO/
├── app.py                 # Main Flask application
├── packet_analyzer.py     # Packet analysis engine
├── live_capture.py        # Live capture module
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/
│   │   └── styles.css    # Application styles
│   └── js/
│       └── app.js        # Frontend logic
├── uploads/              # Uploaded PCAP files
└── pcap_files/           # Captured PCAP files
```

## 🔧 Configuration

### Change Secret Key
Edit `app.py`:
```python
app.secret_key = 'your-secure-secret-key-here'
```

### Modify Upload Limits
Edit `app.py`:
```python
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB
```

### Add Users
Edit the `users_db` dictionary in `app.py`:
```python
users_db = {
    'newuser': {
        'id': 3,
        'username': 'newuser',
        'password': hashlib.sha256('password'.encode()).hexdigest(),
        'role': 'user'  # or 'admin'
    }
}
```

## 🔒 Security Considerations

1. **Change Default Credentials**: Update default passwords immediately
2. **Use HTTPS**: Deploy with SSL/TLS in production
3. **Database**: Replace in-memory storage with proper database
4. **Input Validation**: All file uploads are validated
5. **Session Security**: Secure session cookies enabled
6. **Access Control**: Role-based permissions enforced

## 🐛 Troubleshooting

### "Permission Denied" on Packet Capture
- **Windows**: Run as Administrator
- **Linux/Mac**: Run with `sudo python app.py`

### "No module named 'scapy'"
```bash
pip install scapy
```

### "TShark not found"
- Install Wireshark/TShark
- Add to system PATH

### Interface Not Showing
- Check network adapter permissions
- Verify Npcap/WinPcap installation (Windows)

## 📊 Analysis Capabilities

### Supported Protocols
- Ethernet, IP, IPv6
- TCP, UDP, ICMP
- ARP, DNS
- HTTP, HTTPS (detection)
- Custom protocol support via Scapy

### Analysis Features
- Protocol distribution
- Packet timeline
- Network conversations
- Top talkers (sources/destinations)
- Port analysis
- Hex dump inspection
- DNS query extraction
- HTTP request detection

## 🎯 Use Cases

- **Network Forensics**: Investigate security incidents
- **Traffic Analysis**: Understand network behavior
- **Protocol Development**: Debug network applications
- **Education**: Learn packet-level networking
- **Security Research**: Analyze malware traffic
- **Performance Tuning**: Identify bottlenecks

## 🚧 Future Enhancements

- [ ] Real-time packet streaming
- [ ] Advanced filtering (BPF syntax)
- [ ] Export analysis reports (PDF/CSV)
- [ ] Packet replay functionality
- [ ] Integration with threat intelligence
- [ ] Multi-user database backend
- [ ] WebSocket for live updates
- [ ] Packet injection capabilities

## 📝 License

MIT License - See LICENSE file for details

## 👥 Contributing

Contributions are welcome! Please feel free to submit pull requests.

## 📧 Support

For issues and questions, please open an issue on the repository.

## ⚠️ Legal Notice

This tool is for authorized network analysis only. Ensure you have proper authorization before capturing network traffic. Unauthorized packet capture may be illegal in your jurisdiction.

---

**Built with ❤️ for network security professionals and enthusiasts**
