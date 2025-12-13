from scapy.all import rdpcap, IP, TCP, UDP, ICMP, ARP, DNS, Raw
from collections import defaultdict, Counter

class PacketAnalyzer:
    def __init__(self, pcap_file):
        self.pcap_file = pcap_file
        self.packets = []
        self.protocols = Counter()
        self.conversations = defaultdict(lambda: {'packets': 0, 'bytes': 0})
        self.dns_queries = []
        self.http_requests = []
        
    def analyze(self):
        """Perform comprehensive packet analysis"""
        try:
            self.packets = rdpcap(self.pcap_file)
        except Exception as e:
            raise Exception(f"Failed to read PCAP file: {str(e)}")
        
        results = {
            'summary': self._get_summary(),
            'protocols': self._analyze_protocols(),
            'conversations': self._analyze_conversations(),
            'timeline': self._create_timeline(),
            'packet_details': self._get_packet_details(),
            'dns_queries': self.dns_queries,
            'http_requests': self.http_requests,
            'statistics': self._calculate_statistics()
        }
        
        return results
    
    def _get_summary(self):
        """Get basic summary statistics"""
        total_size = sum(len(pkt) for pkt in self.packets)
        
        return {
            'total_packets': len(self.packets),
            'total_bytes': total_size,
            'duration': self._get_duration(),
            'avg_packet_size': total_size / len(self.packets) if self.packets else 0
        }
    
    def _get_duration(self):
        """Calculate capture duration"""
        if len(self.packets) < 2:
            return 0
        return float(self.packets[-1].time - self.packets[0].time)
    
    def _analyze_protocols(self):
        """Analyze protocol distribution"""
        protocol_count = Counter()
        
        for pkt in self.packets:
            if IP in pkt:
                if TCP in pkt:
                    protocol_count['TCP'] += 1
                    # Check for HTTP
                    if pkt[TCP].dport == 80 or pkt[TCP].sport == 80:
                        protocol_count['HTTP'] += 1
                        self._extract_http(pkt)
                    elif pkt[TCP].dport == 443 or pkt[TCP].sport == 443:
                        protocol_count['HTTPS'] += 1
                elif UDP in pkt:
                    protocol_count['UDP'] += 1
                    # Check for DNS
                    if pkt[UDP].dport == 53 or pkt[UDP].sport == 53:
                        protocol_count['DNS'] += 1
                        self._extract_dns(pkt)
                elif ICMP in pkt:
                    protocol_count['ICMP'] += 1
                else:
                    protocol_count['Other IP'] += 1
            elif ARP in pkt:
                protocol_count['ARP'] += 1
            else:
                protocol_count['Other'] += 1
        
        return dict(protocol_count)
    
    def _analyze_conversations(self):
        """Analyze network conversations"""
        conversations = {}
        
        for pkt in self.packets:
            if IP in pkt:
                src = pkt[IP].src
                dst = pkt[IP].dst
                
                # Create conversation key (sorted to group bidirectional traffic)
                conv_key = tuple(sorted([src, dst]))
                
                if conv_key not in conversations:
                    conversations[conv_key] = {
                        'endpoints': list(conv_key),
                        'packets': 0,
                        'bytes': 0,
                        'protocols': set()
                    }
                
                conversations[conv_key]['packets'] += 1
                conversations[conv_key]['bytes'] += len(pkt)
                
                if TCP in pkt:
                    conversations[conv_key]['protocols'].add('TCP')
                elif UDP in pkt:
                    conversations[conv_key]['protocols'].add('UDP')
                elif ICMP in pkt:
                    conversations[conv_key]['protocols'].add('ICMP')
        
        # Convert sets to lists for JSON serialization
        for conv in conversations.values():
            conv['protocols'] = list(conv['protocols'])
        
        # Sort by packet count and return top conversations
        sorted_convs = sorted(conversations.items(), 
                            key=lambda x: x[1]['packets'], 
                            reverse=True)[:20]
        
        return [{'id': i, **conv} for i, (_, conv) in enumerate(sorted_convs)]
    
    def _create_timeline(self):
        """Create packet timeline"""
        if not self.packets:
            return []
        
        timeline = []
        start_time = float(self.packets[0].time)
        
        # Sample packets for timeline (max 100 points)
        step = max(1, len(self.packets) // 100)
        
        for i in range(0, len(self.packets), step):
            pkt = self.packets[i]
            timeline.append({
                'time': float(pkt.time) - start_time,
                'packet_num': i,
                'size': len(pkt)
            })
        
        return timeline
    
    def _get_packet_details(self, limit=100):
        """Get detailed information for packets"""
        details = []
        
        for i, pkt in enumerate(self.packets[:limit]):
            packet_info = {
                'number': i + 1,
                'time': float(pkt.time),
                'length': len(pkt),
                'protocol': self._get_packet_protocol(pkt),
                'src': '',
                'dst': '',
                'info': ''
            }
            
            if IP in pkt:
                packet_info['src'] = pkt[IP].src
                packet_info['dst'] = pkt[IP].dst
                
                if TCP in pkt:
                    packet_info['src'] += f":{pkt[TCP].sport}"
                    packet_info['dst'] += f":{pkt[TCP].dport}"
                    packet_info['info'] = f"TCP {pkt[TCP].flags}"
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
            
            # Add hex dump
            packet_info['hex_dump'] = self._get_hex_dump(bytes(pkt))
            
            details.append(packet_info)
        
        return details
    
    def _get_packet_protocol(self, pkt):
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
        else:
            return 'Unknown'
    
    def _get_hex_dump(self, data, bytes_per_line=16):
        """Generate hex dump of packet data"""
        lines = []
        for i in range(0, min(len(data), 256), bytes_per_line):  # Limit to 256 bytes
            chunk = data[i:i+bytes_per_line]
            hex_part = ' '.join(f'{b:02x}' for b in chunk)
            ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            lines.append(f"{i:04x}  {hex_part:<48}  {ascii_part}")
        return '\n'.join(lines)
    
    def _extract_dns(self, pkt):
        """Extract DNS queries"""
        try:
            if DNS in pkt and pkt[DNS].qd:
                query = pkt[DNS].qd.qname.decode('utf-8', errors='ignore')
                self.dns_queries.append({
                    'query': query,
                    'src': pkt[IP].src if IP in pkt else 'Unknown'
                })
        except:
            pass
    
    def _extract_http(self, pkt):
        """Extract HTTP requests"""
        try:
            if Raw in pkt:
                payload = pkt[Raw].load.decode('utf-8', errors='ignore')
                if payload.startswith(('GET', 'POST', 'PUT', 'DELETE')):
                    lines = payload.split('\r\n')
                    if lines:
                        self.http_requests.append({
                            'method': lines[0].split()[0],
                            'url': lines[0].split()[1] if len(lines[0].split()) > 1 else '',
                            'src': pkt[IP].src if IP in pkt else 'Unknown'
                        })
        except:
            pass
    
    def _calculate_statistics(self):
        """Calculate advanced statistics"""
        if not self.packets:
            return {}
        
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
