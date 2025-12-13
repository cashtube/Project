# 🎯 CSPRO - Quick Reference Card

## 🚀 Start Commands

```bash
# V1 - Simple Version
python app.py

# V2 - Advanced Version  
python app_v2.py
```

## 🔑 Login

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| User | user | user123 |

## 📊 Feature Matrix

```
Feature                    V1    V2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Authentication             ✅    ✅
Role-Based Access          ✅    ✅
PCAP Upload               ✅    ✅
Packet Analysis           ✅    ✅✅
Live Capture              ✅    ✅
Dashboard                 ✅    ✅
Protocol Detection        ✅    ✅✅
Hex Dump Viewer           ✅    ✅
Network Conversations     ✅    ✅
Statistics                ✅    ✅
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Database Persistence      ❌    ✅
Security Analysis         ❌    ✅
Bandwidth Analysis        ❌    ✅
Export Functionality      ❌    ✅
Modular Code             ❌    ✅
Type Hints               ❌    ✅
Centralized Config       ❌    ✅
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## 🎨 Architecture

### V1 - Monolithic
```
app.py (300+ lines)
├── Routes
├── Authentication  
├── Analysis
├── Capture
└── Database (in-memory)
```

### V2 - Modular
```
app_v2.py (main)
├── config.py (settings)
├── database.py (persistence)
├── auth.py (authentication)
├── packet_analyzer_v2.py (analysis)
└── live_capture.py (capture)
```

## 📁 Key Files

```
Essential:
  app.py / app_v2.py      - Main application
  templates/index.html    - UI
  static/css/styles.css   - Styling
  static/js/app.js        - Frontend logic

V2 Only:
  config.py              - Configuration
  database.py            - Data layer
  auth.py                - Auth module
  cspro.db               - SQLite DB

Documentation:
  README.md              - Full docs
  QUICKSTART.md          - Quick guide
  UPGRADE_V2.md          - V2 features
  SUMMARY.md             - Overview
```

## 🔧 Common Tasks

### Upload PCAP
1. Login
2. Click "Select File"
3. Choose PCAP from `uploads/`
4. Wait for analysis
5. View dashboard

### Live Capture (Admin)
1. Login as admin
2. Go to "Live Capture"
3. Select interface
4. Set packet count
5. Click "Start Capture"
6. Click "Stop" when done

### View Analysis
1. Go to "Analysis" tab
2. Select session
3. Click "Load Analysis"
4. Explore tabs:
   - Overview
   - Packets
   - Conversations
   - Statistics

## 🐛 Quick Fixes

```
Problem: Login not working
Fix: Clear cache (Ctrl+Shift+Delete)
     Hard refresh (Ctrl+F5)

Problem: Empty dashboard
Fix: Upload a PCAP file first

Problem: Live capture fails
Fix: Run as Administrator
     Check Wireshark installed

Problem: Database error (V2)
Fix: del cspro.db
     python app_v2.py
```

## 📊 Protocol Support

```
Layer 2:  Ethernet, ARP
Layer 3:  IP, IPv6, ICMP
Layer 4:  TCP, UDP
Layer 7:  HTTP, HTTPS, DNS, SSH, FTP, DHCP
```

## 🎯 Use Cases

```
V1 Best For:
  ✓ Learning
  ✓ Quick testing
  ✓ Simple deployments
  ✓ Understanding basics

V2 Best For:
  ✓ Production use
  ✓ Long-term projects
  ✓ Advanced analysis
  ✓ Team development
  ✓ Data persistence
```

## 📈 Performance

```
Metric              V1        V2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Startup            ~1s       ~1.5s
Analysis Speed     Fast      Fast
Memory Usage       Low       Medium
Code Lines         ~300      ~500 (modular)
Maintainability    Good      Excellent
Extensibility      Limited   High
```

## 🔗 URLs

```
Main App:     http://localhost:5000
Test Page:    http://localhost:5000/test
API Docs:     See README.md
```

## 💡 Pro Tips

```
1. Start with V1 to learn
2. Switch to V2 for production
3. Upload sample_traffic.pcap first
4. Use test page for debugging
5. Run as admin for live capture
6. Export data with V2 API
7. Customize config.py in V2
8. Check browser console for errors
```

## 🎓 Learning Path

```
1. Run V1
   └─ Understand basics

2. Upload PCAP
   └─ See analysis

3. Explore features
   └─ Dashboard, Analysis, Sessions

4. Try live capture
   └─ Admin privileges needed

5. Switch to V2
   └─ Advanced features

6. Customize
   └─ Edit config, extend features
```

## 📞 Quick Help

```
Issue                Solution
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Can't login          Check credentials
                     Clear browser cache

Empty dashboard      Upload PCAP file
                     Click refresh

Capture fails        Run as admin
                     Check Wireshark

Import error         Install requirements
                     pip install -r requirements.txt

Port in use          Stop other server
                     Change port in code
```

---

**🎊 Quick Start: `python app.py` → Login → Upload PCAP → Analyze!** 🎊
