"""
Enhanced Live Capture Module for CSPRO
Real-time packet capture with streaming capabilities
"""

from scapy.all import sniff, wrpcap, IP, TCP, UDP, ICMP, ARP, Raw
import threading
import time
from typing import List, Dict, Callable, Optional
from collections import deque

class EnhancedLiveCapture:
    """Enhanced live packet capture with real-time streaming"""
    
    def __init__(self, interface: str, output_file: str, packet_count: int = 100):
        self.interface = interface
        self.output_file = output_file
        self.packet_count = packet_count
        self.packets = []
        self.packet_buffer = deque(maxlen=1000)  # Keep last 1000 packets in memory
        self.is_running = False
        self.lock = threading.Lock()
        self.callbacks = []
        self.stats = {
            'total_packets': 0,
            'protocols': {},
            'bytes_captured': 0,
            'start_time': None,
            'last_packet_time': None
        }
    
    def add_callback(self, callback: Callable):
        """Add callback for real-time packet updates"""
        self.callbacks.append(callback)
    
    def packet_handler(self, packet):
        """Handle captured packets with enhanced processing"""
        with self.lock:
            # Store packet
            self.packets.append(packet)
            self.packet_buffer.append(packet)
            
            # Update statistics
            self.stats['total_packets'] += 1
            self.stats['bytes_captured'] += len(packet)
            self.stats['last_packet_time'] = time.time()
            
            if self.stats['start_time'] is None:
                self.stats['start_time'] = time.time()
            
            # Update protocol stats
            protocol = self._get_protocol(packet)
            self.stats['protocols'][protocol] = self.stats['protocols'].get(protocol, 0) + 1
            
            # Create packet info for streaming
            packet_info = self._extract_packet_info(packet)
            
            # Call callbacks for real-time updates
            for callback in self.callbacks:
                try:
                    callback(packet_info)
                except:
                    pass
            
            # Stop if reached packet count
            if len(self.packets) >= self.packet_count:
                self.stop()
    
    def _get_protocol(self, packet) -> str:
        """Determine packet protocol"""
        if TCP in packet:
            return 'TCP'
        elif UDP in packet:
            return 'UDP'
        elif ICMP in packet:
            return 'ICMP'
        elif ARP in packet:
            return 'ARP'
        elif IP in packet:
            return 'IP'
        return 'Other'
    
    def _extract_packet_info(self, packet) -> Dict:
        """Extract detailed packet information"""
        info = {
            'number': self.stats['total_packets'],
            'time': time.time(),
            'length': len(packet),
            'protocol': self._get_protocol(packet),
            'src': '',
            'dst': '',
            'sport': None,
            'dport': None,
            'info': '',
            'hex_dump': self._get_hex_dump(bytes(packet)),
            'raw_data': bytes(packet).hex()[:200]  # First 100 bytes as hex
        }
        
        # Extract IP layer info
        if IP in packet:
            info['src'] = packet[IP].src
            info['dst'] = packet[IP].dst
            info['ttl'] = packet[IP].ttl
            
            # TCP info
            if TCP in packet:
                info['sport'] = packet[TCP].sport
                info['dport'] = packet[TCP].dport
                info['flags'] = str(packet[TCP].flags)
                info['seq'] = packet[TCP].seq
                info['ack'] = packet[TCP].ack
                info['info'] = f"TCP {packet[TCP].flags} {packet[TCP].sport}→{packet[TCP].dport}"
                
                # Check for HTTP
                if packet[TCP].dport == 80 or packet[TCP].sport == 80:
                    info['app_protocol'] = 'HTTP'
                elif packet[TCP].dport == 443 or packet[TCP].sport == 443:
                    info['app_protocol'] = 'HTTPS'
                elif packet[TCP].dport == 22 or packet[TCP].sport == 22:
                    info['app_protocol'] = 'SSH'
            
            # UDP info
            elif UDP in packet:
                info['sport'] = packet[UDP].sport
                info['dport'] = packet[UDP].dport
                info['info'] = f"UDP {packet[UDP].sport}→{packet[UDP].dport}"
                
                # Check for DNS
                if packet[UDP].dport == 53 or packet[UDP].sport == 53:
                    info['app_protocol'] = 'DNS'
            
            # ICMP info
            elif ICMP in packet:
                info['info'] = f"ICMP Type {packet[ICMP].type}"
        
        # ARP info
        elif ARP in packet:
            info['src'] = packet[ARP].psrc
            info['dst'] = packet[ARP].pdst
            info['info'] = "ARP Request" if packet[ARP].op == 1 else "ARP Reply"
        
        return info
    
    def _get_hex_dump(self, data: bytes, bytes_per_line: int = 16) -> str:
        """Generate hex dump of packet data"""
        lines = []
        max_bytes = min(len(data), 256)  # Limit to 256 bytes
        
        for i in range(0, max_bytes, bytes_per_line):
            chunk = data[i:i+bytes_per_line]
            hex_part = ' '.join(f'{b:02x}' for b in chunk)
            ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            lines.append(f"{i:04x}  {hex_part:<48}  {ascii_part}")
        
        return '\n'.join(lines)
    
    def start(self):
        """Start packet capture"""
        self.is_running = True
        self.stats['start_time'] = time.time()
        
        try:
            sniff(
                iface=self.interface,
                prn=self.packet_handler,
                store=False,
                stop_filter=lambda x: not self.is_running
            )
            
            # Save captured packets
            if self.packets:
                wrpcap(self.output_file, self.packets)
        except Exception as e:
            print(f"Capture error: {str(e)}")
            self.is_running = False
    
    def stop(self):
        """Stop packet capture"""
        self.is_running = False
    
    def get_packet_count(self) -> int:
        """Get current packet count"""
        with self.lock:
            return len(self.packets)
    
    def get_recent_packets(self, count: int = 50) -> List[Dict]:
        """Get recent packets for display"""
        with self.lock:
            recent = list(self.packet_buffer)[-count:]
            return [self._extract_packet_info(pkt) for pkt in recent]
    
    def get_statistics(self) -> Dict:
        """Get capture statistics"""
        with self.lock:
            stats = self.stats.copy()
            
            # Calculate duration and rates
            if stats['start_time']:
                duration = time.time() - stats['start_time']
                stats['duration'] = duration
                stats['packets_per_second'] = stats['total_packets'] / duration if duration > 0 else 0
                stats['bytes_per_second'] = stats['bytes_captured'] / duration if duration > 0 else 0
                stats['mbps'] = (stats['bytes_captured'] * 8) / (duration * 1024 * 1024) if duration > 0 else 0
            
            return stats
    
    def get_packet_by_number(self, packet_num: int) -> Optional[Dict]:
        """Get specific packet by number"""
        with self.lock:
            if 0 < packet_num <= len(self.packets):
                return self._extract_packet_info(self.packets[packet_num - 1])
            return None

# Maintain backward compatibility
LiveCapture = EnhancedLiveCapture
