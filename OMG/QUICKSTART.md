# 🚀 CSPRO Quick Start Guide

## ✅ Your Application is Running!

The CSPRO application is successfully running at: **http://localhost:5000**

---

## 📋 Step-by-Step Usage Guide

### 1️⃣ **Login to the Application**

**Admin Account:**
- Username: `admin`
- Password: `admin123`
- Access: Full access (Dashboard, Live Capture, Analysis, Sessions)

**User Account:**
- Username: `user`
- Password: `user123`
- Access: Limited (Dashboard, Analysis, Sessions only)

---

### 2️⃣ **Upload a PCAP File for Analysis**

You have 2 PCAP files ready to upload:
- `sample_traffic.pcap` (6.7 KB - 100 packets)
- `20251213_130650_british_capture.pcapng` (251 KB - real capture)

**How to Upload:**
1. Login to the dashboard
2. Scroll down to the **"Upload PCAP File"** section
3. Click **"Select File"**
4. Choose one of the PCAP files from the `uploads` folder
5. Wait for analysis to complete
6. The dashboard will automatically populate with data!

---

### 3️⃣ **View Dashboard Statistics**

Once you upload a file, you'll see:
- ✅ **Total Packets** analyzed
- ✅ **Protocol Distribution** (pie chart)
- ✅ **Analysis Sessions** count
- ✅ **Active Captures** status

---

### 4️⃣ **Explore Packet Analysis**

After uploading, click on the **"Analysis"** tab to:
- 📊 View **Overview** with summary statistics
- 📦 Browse **Packets** table with detailed information
- 🔍 Click any packet to see **Hex Dump**
- 💬 View **Conversations** between endpoints
- 📈 Check **Statistics** (top IPs, ports)

---

### 5️⃣ **Live Packet Capture (Admin Only)**

**Requirements:**
- Must be logged in as **admin**
- Application must run with **Administrator privileges**

**Steps:**
1. Go to **"Live Capture"** tab
2. Select a **Network Interface** from dropdown
3. Set **Packet Count** (default: 100)
4. Click **"Start Capture"**
5. Wait for packets to be captured
6. Click **"Stop Capture"**
7. The captured file will be automatically analyzed

---

## 🎯 Quick Test Workflow

### **Option A: Upload Existing File (Fastest)**
```
1. Login as admin
2. Click "Select File" on dashboard
3. Navigate to: C:\Users\kastu\Downloads\OMG\uploads\
4. Select: sample_traffic.pcap
5. Wait 2-3 seconds for analysis
6. Dashboard will show protocol distribution!
```

### **Option B: Generate New Sample**
```
1. Open terminal in OMG folder
2. Run: python generate_sample.py
3. Upload the generated file through web interface
```

### **Option C: Live Capture (Advanced)**
```
1. Close the current server (Ctrl+C)
2. Run as Administrator: python app.py
3. Login as admin
4. Go to Live Capture tab
5. Select network interface
6. Start capture
```

---

## 🔧 Troubleshooting

### **Dashboard shows no data?**
- ✅ Make sure you've **uploaded a PCAP file**
- ✅ Check that the file uploaded successfully
- ✅ Look for the success notification
- ✅ Refresh the dashboard (click 🔄 button)

### **Can't see Live Capture tab?**
- ✅ Make sure you're logged in as **admin** (not user)
- ✅ User accounts don't have access to live capture

### **Live Capture fails?**
- ✅ Run the application as **Administrator**
- ✅ Make sure Wireshark/Npcap is installed
- ✅ Select a valid network interface

### **Protocol chart is empty?**
- ✅ Upload a PCAP file first
- ✅ The dashboard starts empty until you analyze files

---

## 📊 Understanding the Dashboard

### **Stat Cards:**
- **Total Packets**: Sum of all packets across all sessions
- **Analysis Sessions**: Number of PCAP files analyzed
- **Active Captures**: Currently running live captures
- **Protocols Detected**: Unique protocols found

### **Protocol Distribution Chart:**
Shows breakdown of:
- TCP, UDP, ICMP packets
- HTTP, HTTPS, DNS traffic
- ARP requests
- Other protocols

### **Recent Activity:**
- File uploads
- Capture sessions
- Analysis completions

---

## 🎨 Features Overview

### ✅ **Implemented Features:**
- [x] Role-based authentication (Admin/User)
- [x] PCAP file upload and analysis
- [x] Deep packet inspection
- [x] Protocol distribution analysis
- [x] Network conversation tracking
- [x] Packet hex dump viewer
- [x] Live packet capture (Admin)
- [x] Session management
- [x] Interactive dashboard
- [x] Real-time statistics

### 🔬 **Analysis Capabilities:**
- Protocol detection (TCP, UDP, ICMP, ARP, DNS, HTTP)
- Source/Destination IP tracking
- Port analysis
- Packet timeline
- Conversation flows
- DNS query extraction
- HTTP request detection
- Top talkers identification

---

## 📁 File Locations

```
C:\Users\kastu\Downloads\OMG\
├── app.py                    # Main Flask application
├── packet_analyzer.py        # Packet analysis engine
├── live_capture.py          # Live capture module
├── uploads/                 # Uploaded PCAP files
│   ├── sample_traffic.pcap
│   └── 20251213_130650_british_capture.pcapng
├── pcap_files/              # Live captured files
├── templates/               # HTML templates
│   ├── index.html          # Main application
│   └── test.html           # Login test page
└── static/
    ├── css/styles.css      # Application styles
    └── js/app.js           # Frontend logic
```

---

## 🎓 Next Steps

1. **Upload a PCAP file** to see the dashboard populate
2. **Explore the Analysis tab** to see detailed packet information
3. **Try Live Capture** (as admin with elevated privileges)
4. **Check Sessions tab** to see all analyzed files
5. **Customize** the application for your needs

---

## 🆘 Need Help?

### **Test Pages:**
- Main App: http://localhost:5000
- Login Test: http://localhost:5000/test
- Test Login: test_login.html (standalone)

### **Test Scripts:**
- `test_backend.py` - Test API endpoints
- `analyze_existing.py` - Analyze PCAP files
- `generate_sample.py` - Create sample traffic

---

## 🎉 You're All Set!

**CSPRO is ready to use!** 

Just upload a PCAP file and start analyzing network traffic! 🚀

---

**Built with:**
- Python + Flask (Backend)
- HTML + CSS + JavaScript (Frontend)
- Scapy + PyShark (Packet Analysis)
- Modern UI with Dark Theme
