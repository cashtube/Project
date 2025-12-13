"""
Advanced Packet Analyzer for CSPRO
Enhanced version with better performance and more features
"""

from scapy.all import rdpcap, IP, TCP, UDP, ICMP, ARP, DNS, Raw, Ether
from collections import defaultdict, Counter
from typing import Dict, List, Optional, Tuple
import time

class AdvancedPacketAnalyzer:
    """Advanced packet analyzer with enhanced features"""
    
    def __init__(self, pcap_file: str):
        self.pcap_file = pcap_file
        self.packets = []
        self.start_time = None
        self.end_time = None
    
    def analyze(self, max_packets: int = None) -> Dict:
        """
        Perform comprehensive packet analysis
        
        Args:
            max_packets: Maximum number of packets to analyze (None = all)
        
        Returns:
            Dictionary containing analysis results
        """
        try:
            # Read packets
            self.packets = rdpcap(self.pcap_file)
            if max_packets:
                self.packets = self.packets[:max_packets]
            
            if not self.packets:
                return self._empty_result()
            
            # Set time bounds
            self.start_time = float(self.packets[0].time)
            self.end_time = float(self.packets[-1].time)
            
            # Perform analysis
            results = {
                'summary': self._get_summary(),
                'protocols': self._analyze_protocols(),
                'conversations': self._analyze_conversations(),
                'timeline': self._create_timeline(),
                'packet_details': self._get_packet_details(limit=100),
                'dns_queries': self._extract_dns(),
                'http_requests': self._extract_http(),
                'statistics': self._calculate_statistics(),
                'security_insights': self._security_analysis(),
                'bandwidth_analysis': self._bandwidth_analysis()
            }
            
            return results
            
        except Exception as e:
            raise Exception(f"Failed to analyze PCAP: {str(e)}")
    
    def _empty_result(self) -> Dict:
        """Return empty result structure"""
        return {
            'summary': {'total_packets': 0, 'total_bytes': 0, 'duration': 0, 'avg_packet_size': 0},
            'protocols': {},
            'conversations': [],
            'timeline': [],
            'packet_details': [],
            'dns_queries': [],
            'http_requests': [],
            'statistics': {'top_sources': [], 'top_destinations': [], 'top_ports': []},
            'security_insights': {},
            'bandwidth_analysis': {}
        }
    
    def _get_summary(self) -> Dict:
        """Get basic summary statistics"""
        total_size = sum(len(pkt) for pkt in self.packets)
        duration = self.end_time - self.start_time if self.end_time > self.start_time else 0
        
        return {
            'total_packets': len(self.packets),
            'total_bytes': total_size,
            'duration': duration,
            'avg_packet_size': total_size / len(self.packets) if self.packets else 0,
            'packets_per_second': len(self.packets) / duration if duration > 0 else 0,
            'bandwidth_bps': (total_size * 8) / duration if duration > 0 else 0
        }
    
    def _analyze_protocols(self) -> Dict[str, int]:
        """Analyze protocol distribution"""
        protocol_count = Counter()
        
        for pkt in self.packets:
            # Layer 3
            if IP in pkt:
                # Layer 4
                if TCP in pkt:
                    protocol_count['TCP'] += 1
                    # Application layer
                    if pkt[TCP].dport == 80 or pkt[TCP].sport == 80:
                        protocol_count['HTTP'] += 1
                    elif pkt[TCP].dport == 443 or pkt[TCP].sport == 443:
                        protocol_count['HTTPS'] += 1
                    elif pkt[TCP].dport == 22 or pkt[TCP].sport == 22:
                        protocol_count['SSH'] += 1
                    elif pkt[TCP].dport == 21 or pkt[TCP].sport == 21:
                        protocol_count['FTP'] += 1
                        
                elif UDP in pkt:
                    protocol_count['UDP'] += 1
                    if pkt[UDP].dport == 53 or pkt[UDP].sport == 53:
                        protocol_count['DNS'] += 1
                    elif pkt[UDP].dport == 67 or pkt[UDP].dport == 68:
                        protocol_count['DHCP'] += 1
                        
                elif ICMP in pkt:
                    protocol_count['ICMP'] += 1
                else:
                    protocol_count['Other IP'] += 1
                    
            elif ARP in pkt:
                protocol_count['ARP'] += 1
            else:
                protocol_count['Other'] += 1
        
        return dict(protocol_count)
    
    def _analyze_conversations(self, max_conversations: int = 20) -> List[Dict]:
        """Analyze network conversations"""
        conversations = {}
        
        for pkt in self.packets:
            if IP in pkt:
                src = pkt[IP].src
                dst = pkt[IP].dst
                
                # Create bidirectional conversation key
                conv_key = tuple(sorted([src, dst]))
                
                if conv_key not in conversations:
                    conversations[conv_key] = {
                        'endpoints': list(conv_key),
                        'packets': 0,
                        'bytes': 0,
                        'protocols': set(),
                        'ports': set(),
                        'start_time': float(pkt.time),
                        'end_time': float(pkt.time)
                    }
                
                conv = conversations[conv_key]
                conv['packets'] += 1
                conv['bytes'] += len(pkt)
                conv['end_time'] = float(pkt.time)
                
                # Track protocols
                if TCP in pkt:
                    conv['protocols'].add('TCP')
                    conv['ports'].add(pkt[TCP].dport)
                    conv['ports'].add(pkt[TCP].sport)
                elif UDP in pkt:
                    conv['protocols'].add('UDP')
                    conv['ports'].add(pkt[UDP].dport)
                    conv['ports'].add(pkt[UDP].sport)
                elif ICMP in pkt:
                    conv['protocols'].add('ICMP')
        
        # Convert sets to lists and calculate duration
        for conv in conversations.values():
            conv['protocols'] = list(conv['protocols'])
            conv['ports'] = list(conv['ports'])[:10]  # Limit ports
            conv['duration'] = conv['end_time'] - conv['start_time']
        
        # Sort by packet count and return top conversations
        sorted_convs = sorted(
            conversations.items(),
            key=lambda x: x[1]['packets'],
            reverse=True
        )[:max_conversations]
        
        return [{'id': i, **conv} for i, (_, conv) in enumerate(sorted_convs)]
    
    def _create_timeline(self, max_points: int = 100) -> List[Dict]:
        """Create packet timeline"""
        if not self.packets:
            return []
        
        timeline = []
        step = max(1, len(self.packets) // max_points)
        
        for i in range(0, len(self.packets), step):
            pkt = self.packets[i]
            timeline.append({
                'time': float(pkt.time) - self.start_time,
                'packet_num': i,
                'size': len(pkt),
                'protocol': self._get_packet_protocol(pkt)
            })
        
        return timeline
    
    def _get_packet_details(self, limit: int = 100) -> List[Dict]:
        """Get detailed packet information"""
        details = []
        
        for i, pkt in enumerate(self.packets[:limit]):
            packet_info = {
                'number': i + 1,
                'time': float(pkt.time),
                'length': len(pkt),
                'protocol': self._get_packet_protocol(pkt),
                'src': '',
                'dst': '',
                'info': '',
                'flags': ''
            }
            
            if IP in pkt:
                packet_info['src'] = pkt[IP].src
                packet_info['dst'] = pkt[IP].dst
                packet_info['ttl'] = pkt[IP].ttl
                
                if TCP in pkt:
                    packet_info['src'] += f":{pkt[TCP].sport}"
                    packet_info['dst'] += f":{pkt[TCP].dport}"
                    packet_info['info'] = f"TCP {pkt[TCP].flags}"
                    packet_info['flags'] = str(pkt[TCP].flags)
                    packet_info['seq'] = pkt[TCP].seq
                    packet_info['ack'] = pkt[TCP].ack
                    
                elif UDP in pkt:
                    packet_info['src'] += f":{pkt[UDP].sport}"
                    packet_info['dst'] += f":{pkt[UDP].dport}"
                    packet_info['info'] = "UDP"
                    
                elif ICMP in pkt:
                    packet_info['info'] = f"ICMP Type {pkt[ICMP].type}"
                    
            elif ARP in pkt:
                packet_info['src'] = pkt[ARP].psrc
                packet_info['dst'] = pkt[ARP].pdst
                packet_info['info'] = "ARP Request" if pkt[ARP].op == 1 else "ARP Reply"
            
            # Add hex dump (limited)
            packet_info['hex_dump'] = self._get_hex_dump(bytes(pkt))
            
            details.append(packet_info)
        
        return details
    
    def _get_packet_protocol(self, pkt) -> str:
        """Determine packet protocol"""
        if TCP in pkt:
            return 'TCP'
        elif UDP in pkt:
            return 'UDP'
        elif ICMP in pkt:
            return 'ICMP'
        elif ARP in pkt:
            return 'ARP'
        elif IP in pkt:
            return 'IP'
        return 'Unknown'
    
    def _get_hex_dump(self, data: bytes, bytes_per_line: int = 16) -> str:
        """Generate hex dump"""
        lines = []
        for i in range(0, min(len(data), 256), bytes_per_line):
            chunk = data[i:i+bytes_per_line]
            hex_part = ' '.join(f'{b:02x}' for b in chunk)
            ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            lines.append(f"{i:04x}  {hex_part:<48}  {ascii_part}")
        return '\n'.join(lines)
    
    def _extract_dns(self) -> List[Dict]:
        """Extract DNS queries"""
        dns_queries = []
        
        for pkt in self.packets:
            if DNS in pkt and pkt[DNS].qd:
                try:
                    query = pkt[DNS].qd.qname.decode('utf-8', errors='ignore')
                    dns_queries.append({
                        'query': query,
                        'src': pkt[IP].src if IP in pkt else 'Unknown',
                        'time': float(pkt.time) - self.start_time
                    })
                except:
                    pass
        
        return dns_queries[:50]  # Limit to 50
    
    def _extract_http(self) -> List[Dict]:
        """Extract HTTP requests"""
        http_requests = []
        
        for pkt in self.packets:
            if TCP in pkt and Raw in pkt:
                try:
                    payload = pkt[Raw].load.decode('utf-8', errors='ignore')
                    if payload.startswith(('GET', 'POST', 'PUT', 'DELETE', 'HEAD')):
                        lines = payload.split('\r\n')
                        if lines:
                            parts = lines[0].split()
                            http_requests.append({
                                'method': parts[0] if parts else '',
                                'url': parts[1] if len(parts) > 1 else '',
                                'src': pkt[IP].src if IP in pkt else 'Unknown',
                                'time': float(pkt.time) - self.start_time
                            })
                except:
                    pass
        
        return http_requests[:50]  # Limit to 50
    
    def _calculate_statistics(self) -> Dict:
        """Calculate advanced statistics"""
        if not self.packets:
            return {'top_sources': [], 'top_destinations': [], 'top_ports': []}
        
        ip_packets = [pkt for pkt in self.packets if IP in pkt]
        
        src_ips = Counter(pkt[IP].src for pkt in ip_packets)
        dst_ips = Counter(pkt[IP].dst for pkt in ip_packets)
        
        tcp_packets = [pkt for pkt in self.packets if TCP in pkt]
        ports = Counter()
        for pkt in tcp_packets:
            ports[pkt[TCP].dport] += 1
            ports[pkt[TCP].sport] += 1
        
        return {
            'top_sources': [{'ip': ip, 'count': count} for ip, count in src_ips.most_common(10)],
            'top_destinations': [{'ip': ip, 'count': count} for ip, count in dst_ips.most_common(10)],
            'top_ports': [{'port': port, 'count': count} for port, count in ports.most_common(10)]
        }
    
    def _security_analysis(self) -> Dict:
        """Perform basic security analysis"""
        insights = {
            'suspicious_ports': [],
            'port_scans': [],
            'unusual_traffic': []
        }
        
        # Check for suspicious ports
        suspicious_port_list = [23, 135, 139, 445, 3389, 5900]  # Telnet, RPC, SMB, RDP, VNC
        
        for pkt in self.packets:
            if TCP in pkt:
                if pkt[TCP].dport in suspicious_port_list or pkt[TCP].sport in suspicious_port_list:
                    port = pkt[TCP].dport if pkt[TCP].dport in suspicious_port_list else pkt[TCP].sport
                    if port not in [p['port'] for p in insights['suspicious_ports']]:
                        insights['suspicious_ports'].append({
                            'port': port,
                            'protocol': 'TCP',
                            'count': 1
                        })
        
        return insights
    
    def _bandwidth_analysis(self) -> Dict:
        """Analyze bandwidth usage"""
        if not self.packets or self.end_time <= self.start_time:
            return {}
        
        duration = self.end_time - self.start_time
        total_bytes = sum(len(pkt) for pkt in self.packets)
        
        return {
            'total_bytes': total_bytes,
            'duration_seconds': duration,
            'average_bps': (total_bytes * 8) / duration,
            'average_kbps': (total_bytes * 8) / (duration * 1024),
            'average_mbps': (total_bytes * 8) / (duration * 1024 * 1024)
        }

# Maintain backward compatibility
PacketAnalyzer = AdvancedPacketAnalyzer
