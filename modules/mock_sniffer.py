"""
Mock Packet Sniffer untuk testing tanpa Npcap
Menghasilkan dummy packets untuk test UI
"""

from modules.packet_sniffer import PacketSniffer
import threading
import time
import random

class MockPacketSniffer(PacketSniffer):
    """Mock sniffer untuk development/testing"""
    
    def _sniff_packets(self, interface, filter_str):
        """Generate mock packets untuk testing"""
        protocols = ['HTTP', 'DNS', 'TCP', 'UDP', 'ICMP']
        sources = ['192.168.1.100', '192.168.1.101', '192.168.1.102', '10.0.0.1', '10.0.0.2']
        destinations = ['8.8.8.8', '1.1.1.1', '142.250.185.46', '172.217.160.46']
        
        # Track suspicious patterns for testing
        port_seq = 0
        icmp_count = 0
        
        try:
            while self.is_sniffing:
                # Occasional suspicious port access (435, 3306)
                if random.random() < 0.3:  # 30% chance
                    dst_port = random.choice([135, 445, 1433, 3306])  # Suspicious ports
                else:
                    dst_port = random.choice([80, 443, 53, 22, 21, 25, 110, 143])
                
                # Sometimes generate port scan pattern (same IP, multiple ports)
                if random.random() < 0.4:  # 40% chance of port scanning behavior
                    src_ip = '192.168.1.100'  # Consistent source
                    port_seq = (port_seq + 1) % 20
                    dst_port = 8000 + port_seq
                else:
                    src_ip = random.choice(sources)
                
                # Sometimes generate ICMP sweep
                if random.random() < 0.25:  # 25% chance
                    protocol = 'ICMP'
                    src_ip = random.choice(sources)
                else:
                    protocol = random.choice(protocols)
                
                packet_info = {
                    'time': time.strftime('%H:%M:%S'),
                    'src_ip': src_ip,
                    'dst_ip': random.choice(destinations),
                    'protocol': protocol,
                    'src_port': random.randint(1024, 65535),
                    'dst_port': dst_port,
                    'info': f'Mock packet for testing'
                }
                
                # Callback
                if self.callback:
                    self.callback(packet_info)
                    
                # Sleep between packets - faster for testing
                time.sleep(random.uniform(0.3, 1.0))
                
        except Exception as e:
            print(f"Error in mock sniffing: {e}")
            self.is_sniffing = False

# Export untuk digunakan di app.py
__all__ = ['MockPacketSniffer']
