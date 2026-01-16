"""
Export Module
Handles data export to JSON and CSV formats
"""

import json
import csv
from io import StringIO
from datetime import datetime

class DataExporter:
    """Export captured data to various formats"""
    
    @staticmethod
    def export_packets_json(packets):
        """Export packets to JSON"""
        data = {
            'export_time': datetime.now().isoformat(),
            'total_packets': len(packets),
            'packets': packets
        }
        return json.dumps(data, indent=2)
    
    @staticmethod
    def export_packets_csv(packets):
        """Export packets to CSV"""
        if not packets:
            return "No packets to export"
        
        output = StringIO()
        fieldnames = ['time', 'src_ip', 'dst_ip', 'protocol', 'src_port', 'dst_port', 'info']
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        
        writer.writeheader()
        for packet in packets:
            writer.writerow({
                'time': packet.get('time', ''),
                'src_ip': packet.get('src_ip', 'N/A'),
                'dst_ip': packet.get('dst_ip', 'N/A'),
                'protocol': packet.get('protocol', 'UNKNOWN'),
                'src_port': packet.get('src_port', 'N/A'),
                'dst_port': packet.get('dst_port', 'N/A'),
                'info': packet.get('info', '')
            })
        
        return output.getvalue()
    
    @staticmethod
    def export_threats_json(threats):
        """Export threats to JSON"""
        data = {
            'export_time': datetime.now().isoformat(),
            'total_threats': len(threats),
            'threats': threats
        }
        return json.dumps(data, indent=2)
    
    @staticmethod
    def export_threats_csv(threats):
        """Export threats to CSV"""
        if not threats:
            return "No threats to export"
        
        output = StringIO()
        fieldnames = ['timestamp', 'type', 'severity', 'source_ip', 'message']
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        
        writer.writeheader()
        for threat in threats:
            writer.writerow({
                'timestamp': threat.get('timestamp', ''),
                'type': threat.get('type', ''),
                'severity': threat.get('severity', ''),
                'source_ip': threat.get('source_ip', ''),
                'message': threat.get('message', '')
            })
        
        return output.getvalue()
    
    @staticmethod
    def export_statistics_json(stats):
        """Export statistics to JSON"""
        data = {
            'export_time': datetime.now().isoformat(),
            'statistics': stats
        }
        return json.dumps(data, indent=2)
