"""
Packet Analyzer Module
Analyzes captured packets for statistics and patterns
"""

from collections import Counter, defaultdict
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class PacketAnalyzer:
    """Analyze captured packets"""
    
    def __init__(self):
        """Initialize packet analyzer"""
        self.packets = []
        self.start_time = datetime.now()
        self.protocol_timeline = defaultdict(int)
        
    def add_packet(self, packet_data):
        """Add packet to analysis"""
        self.packets.append(packet_data)
        
        # Track protocol timeline
        protocol = packet_data.get('protocol', 'UNKNOWN')
        self.protocol_timeline[protocol] = self.protocol_timeline.get(protocol, 0) + 1
        
    def add_packets(self, packets):
        """Add multiple packets"""
        for packet in packets:
            self.add_packet(packet)
        
    def get_protocol_distribution(self):
        """Get protocol distribution statistics"""
        if not self.packets:
            return {}
            
        protocols = [p.get('protocol', 'UNKNOWN') for p in self.packets]
        distribution = dict(Counter(protocols))
        return distribution
        
    def get_top_source_ips(self, limit=10):
        """Get top source IPs"""
        if not self.packets:
            return {}
            
        source_ips = [p.get('src_ip', 'N/A') for p in self.packets]
        ip_counts = dict(Counter(source_ips))
        
        # Sort and limit
        top_ips = dict(sorted(ip_counts.items(), key=lambda x: x[1], reverse=True)[:limit])
        return top_ips
        
    def get_top_destination_ips(self, limit=10):
        """Get top destination IPs"""
        if not self.packets:
            return {}
            
        dest_ips = [p.get('dst_ip', 'N/A') for p in self.packets]
        ip_counts = dict(Counter(dest_ips))
        
        # Sort and limit
        top_ips = dict(sorted(ip_counts.items(), key=lambda x: x[1], reverse=True)[:limit])
        return top_ips
        
    def get_top_ports(self, limit=10):
        """Get top ports used"""
        if not self.packets:
            return {}
            
        ports = [p.get('dst_port', 'N/A') for p in self.packets if p.get('dst_port') != 'N/A']
        port_counts = dict(Counter(ports))
        
        # Sort and limit
        top_ports = dict(sorted(port_counts.items(), key=lambda x: x[1], reverse=True)[:limit])
        return top_ports
        
    def get_statistics(self):
        """Get comprehensive statistics"""
        if not self.packets:
            return {
                'total_packets': 0,
                'unique_sources': 0,
                'unique_destinations': 0,
                'protocols': {},
                'top_source_ips': {},
                'top_destination_ips': {},
                'top_ports': {},
                'capture_duration': 0,
                'packets_per_second': 0
            }
            
        unique_sources = len(set(p.get('src_ip') for p in self.packets if p.get('src_ip') != 'N/A'))
        unique_dests = len(set(p.get('dst_ip') for p in self.packets if p.get('dst_ip') != 'N/A'))
        
        # Calculate duration and packets per second
        duration = (datetime.now() - self.start_time).total_seconds()
        pps = len(self.packets) / duration if duration > 0 else 0
        
        return {
            'total_packets': len(self.packets),
            'unique_sources': unique_sources,
            'unique_destinations': unique_dests,
            'protocols': self.get_protocol_distribution(),
            'top_source_ips': self.get_top_source_ips(limit=5),
            'top_destination_ips': self.get_top_destination_ips(limit=5),
            'top_ports': self.get_top_ports(limit=5),
            'capture_duration': round(duration, 2),
            'packets_per_second': round(pps, 2)
        }
        
    def get_port_distribution(self):
        """Get distribution of destination ports"""
        if not self.packets:
            return {}
            
        ports = defaultdict(int)
        for p in self.packets:
            port = p.get('dst_port', 'N/A')
            if port != 'N/A':
                port_name = self._get_port_name(port)
                ports[port_name] += 1
                
        return dict(sorted(ports.items(), key=lambda x: x[1], reverse=True))
        
    @staticmethod
    def _get_port_name(port):
        """Get common port names"""
        port_names = {
            80: 'HTTP (80)',
            443: 'HTTPS (443)',
            53: 'DNS (53)',
            22: 'SSH (22)',
            21: 'FTP (21)',
            25: 'SMTP (25)',
            110: 'POP3 (110)',
            143: 'IMAP (143)',
            3306: 'MySQL (3306)',
            3389: 'RDP (3389)',
        }
        return port_names.get(port, f'Port {port}')
        
    def get_ip_pair_connections(self):
        """Get most common source-destination IP pairs"""
        if not self.packets:
            return {}
            
        pairs = Counter()
        for p in self.packets:
            src = p.get('src_ip', 'N/A')
            dst = p.get('dst_ip', 'N/A')
            if src != 'N/A' and dst != 'N/A':
                pairs[(src, dst)] += 1
                
        result = {}
        for (src, dst), count in pairs.most_common(10):
            result[f'{src} → {dst}'] = count
            
        return result
        
    def get_protocol_timeline(self):
        """Get protocol statistics over time"""
        return dict(self.protocol_timeline)
        
    def clear_packets(self):
        """Clear all packets"""
        self.packets = []
