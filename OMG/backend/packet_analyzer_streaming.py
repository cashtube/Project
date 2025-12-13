"""
Streaming Packet Analyzer for CSPRO
Optimized for large files and robust analysis.
"""

from scapy.all import PcapReader, IP, TCP, UDP, ICMP, ARP, DNS, Raw
from collections import defaultdict, Counter
import json
import os
import time

class StreamingPacketAnalyzer:
    """
    Analyzes PCAP files iteratively (streaming) to avoid Memory Errors on large files.
    """
    
    def __init__(self, pcap_file):
        self.pcap_file = pcap_file
        self.stats = {
            'total_packets': 0,
            'total_bytes': 0,
            'start_time': None,
            'end_time': None,
            'protocols': Counter(),
            'top_sources': Counter(),
            'top_destinations': Counter(),
            'top_ports': Counter()
        }
        self.conversations = defaultdict(lambda: {'packets': 0, 'bytes': 0, 'protocols': set()})
        self.dns_queries = []
        self.http_requests = []
        self.security_alerts = []
    
    def analyze_and_save(self, db, session_id, user_id, filename):
        """
        Analyze file and save packets to DB in batches.
        Returns the summary results.
        """
        try:
            reader = PcapReader(self.pcap_file)
        except Exception as e:
            raise Exception(f"Failed to open PCAP file: {str(e)}")

        batch_size = 1000
        packet_batch = []
        
        start_process_time = time.time()
        
        try:
            for i, pkt in enumerate(reader):
                # Basic Metadata
                pkt_time = float(pkt.time)
                pkt_len = len(pkt)
                
                if self.stats['start_time'] is None:
                    self.stats['start_time'] = pkt_time
                self.stats['end_time'] = pkt_time
                
                self.stats['total_packets'] += 1
                self.stats['total_bytes'] += pkt_len

                # Process Packet Details
                packet_info = self._process_packet(pkt, i + 1)
                packet_batch.append(packet_info)
                
                # Save batch
                if len(packet_batch) >= batch_size:
                    db.save_packets(session_id, packet_batch)
                    packet_batch = []
            
            # Save remaining packets
            if packet_batch:
                db.save_packets(session_id, packet_batch)

        except Exception as e:
            # If a single packet fails, we still want to save what we have
            print(f"Warning: Stopped analysis early due to error: {e}")
        finally:
            reader.close()

        # Compute Final Statistics
        duration = (self.stats['end_time'] - self.stats['start_time']) if self.stats['end_time'] and self.stats['start_time'] else 0
        
        final_results = {
            'summary': {
                'total_packets': self.stats['total_packets'],
                'total_bytes': self.stats['total_bytes'],
                'duration': duration,
                'avg_packet_size': self.stats['total_bytes'] / self.stats['total_packets'] if self.stats['total_packets'] > 0 else 0
            },
            'protocols': dict(self.stats['protocols']),
            'conversations': self._format_conversations(),
            'statistics': {
                'top_sources': [{'ip': k, 'count': v} for k, v in self.stats['top_sources'].most_common(10)],
                'top_destinations': [{'ip': k, 'count': v} for k, v in self.stats['top_destinations'].most_common(10)],
                'top_ports': [{'port': k, 'count': v} for k, v in self.stats['top_ports'].most_common(10)]
            },
            'dns_queries': self.dns_queries[:100], # Limit size
            'http_requests': self.http_requests[:100],
            'security_alerts': self.security_alerts
        }

        # Save Session Metadata
        db.save_session(
            session_id=session_id,
            filename=filename,
            filepath=self.pcap_file,
            analysis_data=final_results,
            user_id=user_id
        )
        
        return final_results

    def _process_packet(self, pkt, number):
        """Extract data from a single packet"""
        info = {
            'number': number,
            'time': float(pkt.time),
            'length': len(pkt),
            'protocol': 'Unknown',
            'src': '',
            'dst': '',
            'info': '',
            'hex_dump': self._get_hex_dump(bytes(pkt))[:500] # Limit hex dump size for DB
        }
        
        if IP in pkt:
            src = pkt[IP].src
            dst = pkt[IP].dst
            info['src'] = src
            info['dst'] = dst
            info['protocol'] = 'IP'
            
            self.stats['top_sources'][src] += 1
            self.stats['top_destinations'][dst] += 1
            
            # Layer 4
            if TCP in pkt:
                info['protocol'] = 'TCP'
                sport = pkt[TCP].sport
                dport = pkt[TCP].dport
                info['src'] += f":{sport}"
                info['dst'] += f":{dport}"
                info['info'] = f"TCP {pkt[TCP].flags}"
                
                self.stats['protocols']['TCP'] += 1
                self.stats['top_ports'][dport] += 1
                
                self._update_conversation(src, dst, 'TCP', len(pkt))
                self._check_threats(src, dst, dport, 'TCP')
                self._extract_http(pkt, src)

            elif UDP in pkt:
                info['protocol'] = 'UDP'
                sport = pkt[UDP].sport
                dport = pkt[UDP].dport
                info['src'] += f":{sport}"
                info['dst'] += f":{dport}"
                info['info'] = "UDP"
                
                self.stats['protocols']['UDP'] += 1
                self.stats['top_ports'][dport] += 1
                
                self._update_conversation(src, dst, 'UDP', len(pkt))
                self._extract_dns(pkt, src)
                
            elif ICMP in pkt:
                info['protocol'] = 'ICMP'
                info['info'] = f"ICMP Type {pkt[ICMP].type}"
                self.stats['protocols']['ICMP'] += 1
                self._update_conversation(src, dst, 'ICMP', len(pkt))
                
            else:
                self.stats['protocols']['Other IP'] += 1

        elif ARP in pkt:
            info['protocol'] = 'ARP'
            info['src'] = pkt[ARP].psrc
            info['dst'] = pkt[ARP].pdst
            info['info'] = "ARP"
            self.stats['protocols']['ARP'] += 1
        else:
            self.stats['protocols']['Other'] += 1

        return info

    def _update_conversation(self, src, dst, proto, size):
        key = tuple(sorted([src, dst]))
        self.conversations[key]['packets'] += 1
        self.conversations[key]['bytes'] += size
        self.conversations[key]['protocols'].add(proto)

    def _format_conversations(self):
        sorted_convs = sorted(self.conversations.items(), key=lambda x: x[1]['packets'], reverse=True)[:50]
        return [{
            'endpoints': list(k),
            'packets': v['packets'],
            'bytes': v['bytes'],
            'protocols': list(v['protocols'])
        } for k, v in sorted_convs]

    def _get_hex_dump(self, data):
        return " ".join(f"{b:02x}" for b in data[:64]) + ("..." if len(data) > 64 else "")

    def _check_threats(self, src, dst, port, proto):
        # Basic Threat Detection Rules
        SUSPICIOUS_PORTS = {23: 'Telnet', 4444: 'Metasploit', 6667: 'IRC Botnet'}
        if port in SUSPICIOUS_PORTS:
            alert = f"Suspicious traffic on port {port} ({SUSPICIOUS_PORTS[port]})"
            if len(self.security_alerts) < 50: # Limit alerts
                self.security_alerts.append({
                    'src': src, 'dst': dst, 'alert': alert, 'proto': proto
                })

    def _extract_dns(self, pkt, src):
        try:
            if DNS in pkt and pkt[DNS].qd:
                qname = pkt[DNS].qd.qname.decode('utf-8', errors='ignore')
                if len(self.dns_queries) < 100:
                    self.dns_queries.append({'query': qname, 'src': src})
        except: pass

    def _extract_http(self, pkt, src):
        try:
            if Raw in pkt:
                payload = pkt[Raw].load.decode('utf-8', errors='ignore')
                if payload.startswith(('GET ', 'POST ', 'HTTP/')):
                    line = payload.split('\r\n')[0]
                    if len(self.http_requests) < 100:
                        self.http_requests.append({'request': line[:100], 'src': src})
        except: pass
