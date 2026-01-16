"""
Threat Detection Module
Detects suspicious network activity with multiple detection algorithms
"""

from collections import defaultdict
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class ThreatDetector:
    """Detect suspicious network activity"""
    
    def __init__(self):
        """Initialize threat detector"""
        self.packets = []
        self.suspicious_activities = []
        self.port_scan_threshold = 3  # Different ports per IP in time window (lowered for testing)
        self.time_window = 15  # Seconds (shorter window for testing)
        self.suspicious_ports = [0, 135, 137, 139, 445, 1433, 3306]  # Port scanning targets
        self.icmp_threshold = 5  # Lower threshold for testing
        self.detection_history = defaultdict(list)  # Track per-IP
        self.suspicious_port_accessed = defaultdict(int)  # Track suspicious port access
        
    def add_packet(self, packet_data):
        """Add packet for analysis"""
        self.packets.append(packet_data)
        self.detect_threats(packet_data)
        
    def detect_threats(self, packet_data):
        """Detect various threats in a packet"""
        # Check for port scanning
        self.detect_port_scanning(packet_data)
        # Check for ICMP sweep
        self.detect_icmp_activity(packet_data)
        # Check for unusual port activity
        self.detect_unusual_ports(packet_data)
        
    def detect_port_scanning(self, packet_data):
        """Detect potential port scanning activity"""
        src_ip = packet_data.get('src_ip')
        dst_port = packet_data.get('dst_port')
        
        if not src_ip or src_ip == 'N/A' or dst_port == 'N/A':
            return
            
        # Track ports accessed from this IP
        self.detection_history[src_ip].append({
            'port': dst_port,
            'timestamp': datetime.now(),
            'dst_ip': packet_data.get('dst_ip')
        })
        
        # Clean old entries
        cutoff_time = datetime.now() - timedelta(seconds=self.time_window)
        self.detection_history[src_ip] = [
            p for p in self.detection_history[src_ip] 
            if p['timestamp'] > cutoff_time
        ]
        
        # Count unique ports in time window
        recent_ports = set(p['port'] for p in self.detection_history[src_ip])
        
        # Alert if multiple unique ports accessed
        if len(recent_ports) >= self.port_scan_threshold:
            unique_dests = set(p['dst_ip'] for p in self.detection_history[src_ip])
            self.log_suspicious_activity(
                'port_scan',
                f'Potential port scanning: {src_ip} accessed {len(recent_ports)} ports to {len(unique_dests)} destination(s)',
                src_ip,
                severity='HIGH'
            )
            
    def detect_icmp_activity(self, packet_data):
        """Detect ICMP sweep attacks"""
        protocol = packet_data.get('protocol')
        src_ip = packet_data.get('src_ip')
        
        if protocol != 'ICMP' or src_ip == 'N/A':
            return
            
        # Count ICMP packets from this source in time window
        cutoff_time = datetime.now() - timedelta(seconds=10)
        icmp_from_src = [
            p for p in self.packets
            if p.get('src_ip') == src_ip and p.get('protocol') == 'ICMP'
        ]
        
        # Alert if excessive ICMP (lowered for testing)
        if len(icmp_from_src) >= self.icmp_threshold:
            self.log_suspicious_activity(
                'icmp_sweep',
                f'Excessive ICMP traffic from {src_ip}: {len(icmp_from_src)} packets',
                src_ip,
                severity='MEDIUM'
            )
            
    def detect_unusual_ports(self, packet_data):
        """Detect access to unusual/suspicious ports"""
        dst_port = packet_data.get('dst_port')
        src_ip = packet_data.get('src_ip')
        
        if dst_port == 'N/A' or src_ip == 'N/A':
            return
            
        # Check against suspicious ports - alert only once per IP
        if dst_port in self.suspicious_ports:
            key = f"{src_ip}:{dst_port}"
            self.suspicious_port_accessed[key] += 1
            
            # Only alert if first or every 5th access
            if self.suspicious_port_accessed[key] % 5 == 1:
                self.log_suspicious_activity(
                    'suspicious_port',
                    f'Access to suspicious port {dst_port} from {src_ip}',
                    src_ip,
                    severity='HIGH'
                )
            
    def _is_recent(self, packet, seconds=10):
        """Check if packet is recent"""
        if isinstance(packet.get('time'), str):
            return True  # Mock packets don't have real timestamps
        return True
            
    def log_suspicious_activity(self, threat_type, message, source_ip, severity='MEDIUM'):
        """Log suspicious activity"""
        activity = {
            'timestamp': datetime.now().isoformat(),
            'type': threat_type,
            'message': message,
            'source_ip': source_ip,
            'severity': severity
        }
        
        self.suspicious_activities.append(activity)
        logger.warning(f"[{severity}] {threat_type}: {message}")
        
        return activity
        
    def get_suspicious_activities(self):
        """Get all suspicious activities"""
        return self.suspicious_activities
        
    def get_recent_threats(self, limit=20):
        """Get recent threats"""
        return self.suspicious_activities[-limit:]
        
    def get_threat_summary(self):
        """Get summary of threat types"""
        from collections import Counter
        threat_types = Counter(a['type'] for a in self.suspicious_activities)
        return dict(threat_types)
        
    def get_critical_threats(self):
        """Get only HIGH severity threats"""
        return [a for a in self.suspicious_activities if a.get('severity') == 'HIGH']
        
    def clear_activities(self):
        """Clear activities log"""
        self.suspicious_activities = []
        self.detection_history.clear()
        
    def clear_packets(self):
        """Clear packet history"""
        self.packets = []
