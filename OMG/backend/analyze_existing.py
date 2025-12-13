"""
Auto-analyze existing PCAP files in uploads folder
This will populate the dashboard with data
"""
import os
import hashlib
from datetime import datetime
from packet_analyzer import PacketAnalyzer

# Simulated analysis results storage (matches app.py structure)
analysis_results = {}

UPLOAD_FOLDER = 'uploads'

print("=" * 60)
print("🔍 CSPRO - Auto-analyzing PCAP files")
print("=" * 60)

# Get all PCAP files
pcap_files = [f for f in os.listdir(UPLOAD_FOLDER) 
              if f.endswith(('.pcap', '.pcapng', '.cap'))]

if not pcap_files:
    print("\n❌ No PCAP files found in uploads folder")
    print("Please upload a PCAP file through the web interface")
else:
    print(f"\n📁 Found {len(pcap_files)} PCAP file(s)")
    
    for filename in pcap_files:
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        print(f"\n📦 Analyzing: {filename}")
        print(f"   Size: {os.path.getsize(filepath)} bytes")
        
        try:
            # Analyze the file
            analyzer = PacketAnalyzer(filepath)
            results = analyzer.analyze()
            
            # Create session ID
            session_id = hashlib.md5(filename.encode()).hexdigest()
            
            # Store results
            analysis_results[session_id] = {
                'filename': filename,
                'filepath': filepath,
                'timestamp': datetime.now().isoformat(),
                'results': results
            }
            
            print(f"   ✅ Analysis complete!")
            print(f"   Session ID: {session_id}")
            print(f"   Total Packets: {results['summary']['total_packets']}")
            print(f"   Protocols: {', '.join(results['protocols'].keys())}")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")

print("\n" + "=" * 60)
print("Analysis Summary:")
print(f"  Total Sessions: {len(analysis_results)}")
print(f"  Total Packets: {sum(r['results']['summary']['total_packets'] for r in analysis_results.values())}")
print("=" * 60)

print("\n💡 TIP: The files are analyzed, but you need to upload them")
print("   through the web interface to see them in the dashboard.")
print("   Go to: http://localhost:5000")
print("   Click 'Select File' and upload one of these files:")
for f in pcap_files:
    print(f"   - {f}")
