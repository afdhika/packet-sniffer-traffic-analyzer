"""
Packet Sniffer Module
Handles packet capture using Scapy
"""

from scapy.all import sniff, IP, TCP, UDP, ICMP, DNS, DNSQR, conf
from datetime import datetime
import threading
import logging
import sys

# Use L3 socket on Windows (doesn't require WinPcap/Npcap)
if sys.platform == 'win32':
    conf.use_pcap = False

logger = logging.getLogger(__name__)

class PacketSniffer:
    """Main packet sniffer class"""
    
    def __init__(self, callback=None, packet_count=0):
        """
        Initialize packet sniffer
        
        Args:
            callback: Function to call when packet is captured
            packet_count: Number of packets to capture (0 = infinite)
        """
        self.callback = callback
        self.packet_count = packet_count
        self.is_sniffing = False
        self.sniffer_thread = None
        self.captured_packets = []
        
    def start_sniffing(self, interface=None, filter_str=""):
        """Start packet sniffing in a separate thread"""
        if self.is_sniffing:
            logger.warning("Already sniffing!")
            return False
            
        self.is_sniffing = True
        self.sniffer_thread = threading.Thread(
            target=self._sniff_packets,
            args=(interface, filter_str),
            daemon=True
        )
        self.sniffer_thread.start()
        logger.info(f"Started sniffing on interface: {interface}")
        return True
        
    def stop_sniffing(self):
        """Stop packet sniffing"""
        self.is_sniffing = False
        logger.info("Stopped sniffing")
        return True
        
    def _sniff_packets(self, interface, filter_str):
        """Internal method to sniff packets"""
        try:
            sniff(
                prn=self._packet_callback,
                iface=interface,
                filter=filter_str,
                store=False,
                stop_filter=lambda x: not self.is_sniffing
            )
        except Exception as e:
            logger.error(f"Error during sniffing: {e}")
            self.is_sniffing = False
            
    def _packet_callback(self, packet):
        """Callback function when packet is captured"""
        packet_info = self.parse_packet(packet)
        self.captured_packets.append(packet_info)
        
        if self.callback:
            self.callback(packet_info)
            
    @staticmethod
    def parse_packet(packet):
        """Parse packet and extract information"""
        packet_data = {
            'time': datetime.now().strftime('%H:%M:%S'),
            'src_ip': 'N/A',
            'dst_ip': 'N/A',
            'src_port': 'N/A',
            'dst_port': 'N/A',
            'protocol': 'UNKNOWN',
            'info': ''
        }
        
        # Extract IP layer
        if IP in packet:
            packet_data['src_ip'] = packet[IP].src
            packet_data['dst_ip'] = packet[IP].dst
            
            # Extract TCP
            if TCP in packet:
                packet_data['protocol'] = 'TCP'
                packet_data['src_port'] = packet[TCP].sport
                packet_data['dst_port'] = packet[TCP].dport
                
                # Check for HTTP
                if packet_data['dst_port'] == 80 or packet_data['src_port'] == 80:
                    packet_data['protocol'] = 'HTTP'
                    packet_data['info'] = 'HTTP Traffic'
                    
            # Extract UDP
            elif UDP in packet:
                packet_data['protocol'] = 'UDP'
                packet_data['src_port'] = packet[UDP].sport
                packet_data['dst_port'] = packet[UDP].dport
                
                # Check for DNS
                if packet_data['dst_port'] == 53 or packet_data['src_port'] == 53:
                    packet_data['protocol'] = 'DNS'
                    if DNS in packet:
                        dns_query = packet[DNS].qd.qname.decode() if packet[DNS].qd else 'N/A'
                        packet_data['info'] = f'DNS Query: {dns_query}'
                        
            # Extract ICMP
            elif ICMP in packet:
                packet_data['protocol'] = 'ICMP'
                packet_data['info'] = f'Type: {packet[ICMP].type}'
                
        return packet_data
        
    def get_captured_packets(self):
        """Get all captured packets"""
        return self.captured_packets
        
    def clear_packets(self):
        """Clear captured packets"""
        self.captured_packets = []
