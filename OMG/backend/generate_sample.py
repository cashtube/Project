"""
Sample PCAP Generator for CSPRO Testing
Creates a sample PCAP file with various protocols for testing
"""

from scapy.all import IP, TCP, UDP, ICMP, ARP, Ether, DNS, DNSQR, wrpcap
import random

def generate_sample_pcap(filename='sample_traffic.pcap', packet_count=50):
    """Generate a sample PCAP file with diverse traffic"""
    packets = []
    
    # Sample IPs
    src_ips = ['192.168.1.100', '192.168.1.101', '192.168.1.102']
    dst_ips = ['8.8.8.8', '1.1.1.1', '192.168.1.1', '93.184.216.34']
    
    print(f"Generating {packet_count} sample packets...")
    
    for i in range(packet_count):
        src_ip = random.choice(src_ips)
        dst_ip = random.choice(dst_ips)
        
        # Generate different types of packets
        packet_type = random.choice(['tcp', 'udp', 'icmp', 'dns'])
        
        if packet_type == 'tcp':
            # TCP packet (HTTP, HTTPS, or random)
            sport = random.randint(1024, 65535)
            dport = random.choice([80, 443, 22, 3389, 8080])
            pkt = Ether() / IP(src=src_ip, dst=dst_ip) / TCP(sport=sport, dport=dport, flags='S')
            
        elif packet_type == 'udp':
            # UDP packet
            sport = random.randint(1024, 65535)
            dport = random.choice([53, 123, 161, 5353])
            pkt = Ether() / IP(src=src_ip, dst=dst_ip) / UDP(sport=sport, dport=dport)
            
        elif packet_type == 'dns':
            # DNS query
            pkt = Ether() / IP(src=src_ip, dst='8.8.8.8') / UDP(sport=random.randint(1024, 65535), dport=53) / DNS(rd=1, qd=DNSQR(qname=random.choice(['google.com', 'github.com', 'example.com'])))
            
        else:  # icmp
            # ICMP ping
            pkt = Ether() / IP(src=src_ip, dst=dst_ip) / ICMP()
        
        packets.append(pkt)
    
    # Save to file
    wrpcap(filename, packets)
    print(f"✅ Sample PCAP file created: {filename}")
    print(f"   Total packets: {len(packets)}")
    print(f"   File ready for upload to CSPRO!")

if __name__ == '__main__':
    generate_sample_pcap('uploads/sample_traffic.pcap', 100)
