from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from config import config
from modules import PacketSniffer, PacketAnalyzer, ThreatDetector, DataExporter, Database
from modules.mock_sniffer import MockPacketSniffer
import os
import threading
from collections import defaultdict

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(config[os.getenv('FLASK_ENV', 'development')])

# Initialize SocketIO for real-time communication
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize database
db = Database('data/packet_sniffer.db')

# Initialize packet capture modules
packet_sniffer = None
packet_analyzer = PacketAnalyzer()
threat_detector = ThreatDetector()

# Global variables for packet capture state
capture_state = {
    'is_capturing': False,
    'packets_captured': 0,
    'protocols': defaultdict(int),
    'current_packets': [],
    'source_ips': defaultdict(int),
    'suspicious_count': 0
}

# Lock for thread-safe updates
import threading
capture_lock = threading.Lock()

# Callback function untuk setiap packet yang dicapture
def on_packet_captured(packet_info):
    """Callback when a packet is captured"""
    with capture_lock:
        # Update state
        capture_state['packets_captured'] += 1
        
        protocol = packet_info.get('protocol', 'UNKNOWN')
        capture_state['protocols'][protocol] = capture_state['protocols'].get(protocol, 0) + 1
        
        src_ip = packet_info.get('src_ip', 'N/A')
        capture_state['source_ips'][src_ip] = capture_state['source_ips'].get(src_ip, 0) + 1
        
        # Keep only last 50 packets
        capture_state['current_packets'].append(packet_info)
        if len(capture_state['current_packets']) > 50:
            capture_state['current_packets'].pop(0)
            
        # Add to analyzer
        packet_analyzer.add_packet(packet_info)
        threat_detector.add_packet(packet_info)
        
        # Save packet to database
        try:
            dst_port = packet_info.get('dst_port', 'N/A')
            port = dst_port if dst_port != 'N/A' else None
            db.insert_packet(
                src_ip=src_ip,
                dst_ip=packet_info.get('dst_ip', 'N/A'),
                protocol=protocol,
                port=port,
                info=packet_info.get('info', '')
            )
        except Exception as e:
            print(f"Error saving packet to DB: {e}")
        
        # Check for suspicious activity
        suspicious_acts = threat_detector.get_recent_threats(limit=1)
        if suspicious_acts:
            latest_threat = suspicious_acts[-1]
            capture_state['suspicious_count'] = len(threat_detector.get_suspicious_activities())
            
            # Save threat to database
            try:
                db.insert_suspicious_activity(
                    threat_type=latest_threat.get('type', 'UNKNOWN'),
                    message=latest_threat.get('message', ''),
                    source_ip=latest_threat.get('source_ip', 'N/A')
                )
            except Exception as e:
                print(f"Error saving threat to DB: {e}")
            
            # Emit threat alert to all clients
            socketio.emit('suspicious_activity', {
                'type': latest_threat.get('type'),
                'message': latest_threat.get('message'),
                'severity': latest_threat.get('severity'),
                'source_ip': latest_threat.get('source_ip')
            }, to=None)  # broadcast to all
        
        # Emit to frontend via WebSocket - new packet
        socketio.emit('new_packet', packet_info, to=None)  # broadcast to all

# Routes
@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    """Get current capture status"""
    with capture_lock:
        return jsonify({
            'is_capturing': capture_state['is_capturing'],
            'packets_captured': capture_state['packets_captured'],
            'protocols': dict(capture_state['protocols']),
            'source_ips': dict(capture_state['source_ips']),
            'suspicious_count': capture_state['suspicious_count']
        })

@app.route('/api/analytics')
def get_analytics():
    """Get detailed analytics"""
    stats = packet_analyzer.get_statistics()
    return jsonify(stats)

@app.route('/api/threats')
def get_threats():
    """Get threat information"""
    threats = threat_detector.get_suspicious_activities()
    threat_summary = threat_detector.get_threat_summary()
    critical = threat_detector.get_critical_threats()
    
    return jsonify({
        'total_threats': len(threats),
        'critical_threats': len(critical),
        'recent_threats': threats[-10:],  # Last 10
        'threat_summary': threat_summary,
        'critical_list': critical
    })

@app.route('/api/port-analysis')
def get_port_analysis():
    """Get port analysis"""
    port_dist = packet_analyzer.get_port_distribution()
    ip_pairs = packet_analyzer.get_ip_pair_connections()
    
    return jsonify({
        'port_distribution': port_dist,
        'top_connections': ip_pairs
    })

@app.route('/api/export/packets', methods=['GET'])
def export_packets():
    """Export packets"""
    format_type = request.args.get('format', 'json').lower()
    
    if format_type == 'csv':
        csv_data = DataExporter.export_packets_csv(capture_state['current_packets'])
        return csv_data, 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment;filename=packets.csv'}
    else:
        json_data = DataExporter.export_packets_json(capture_state['current_packets'])
        return json_data, 200, {'Content-Type': 'application/json', 'Content-Disposition': 'attachment;filename=packets.json'}

@app.route('/api/export/threats', methods=['GET'])
def export_threats():
    """Export threats"""
    format_type = request.args.get('format', 'json').lower()
    threats = threat_detector.get_suspicious_activities()
    
    if format_type == 'csv':
        csv_data = DataExporter.export_threats_csv(threats)
        return csv_data, 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment;filename=threats.csv'}
    else:
        json_data = DataExporter.export_threats_json(threats)
        return json_data, 200, {'Content-Type': 'application/json', 'Content-Disposition': 'attachment;filename=threats.json'}

@app.route('/api/export/statistics', methods=['GET'])
def export_statistics():
    """Export statistics"""
    stats = packet_analyzer.get_statistics()
    json_data = DataExporter.export_statistics_json(stats)
    return json_data, 200, {'Content-Type': 'application/json', 'Content-Disposition': 'attachment;filename=statistics.json'}


@app.route('/api/start-capture', methods=['POST'])
def start_capture():
    """Start packet capture"""
    global packet_sniffer
    
    if capture_state['is_capturing']:
        return jsonify({'status': 'warning', 'message': 'Already capturing'})
    
    try:
        # Determine if using mock sniffer
        use_mock = os.getenv('USE_MOCK_SNIFFER', 'False').lower() == 'true'
        
        # Initialize packet sniffer
        if use_mock:
            packet_sniffer = MockPacketSniffer(callback=on_packet_captured)
            print("Using MOCK sniffer for testing")
        else:
            packet_sniffer = PacketSniffer(callback=on_packet_captured)
            print("Using REAL sniffer")
        
        # Determine network interface
        interface = os.getenv('NETWORK_INTERFACE', None)
        
        # Start sniffing
        packet_sniffer.start_sniffing(interface=interface)
        capture_state['is_capturing'] = True
        
        socketio.emit('capture_started', {'message': 'Packet capture started'}, to=None)
        return jsonify({'status': 'success', 'message': 'Capture started'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Error: {str(e)}'})


@app.route('/api/stop-capture', methods=['POST'])
def stop_capture():
    """Stop packet capture"""
    global packet_sniffer
    
    if not capture_state['is_capturing']:
        return jsonify({'status': 'warning', 'message': 'Not capturing'})
    
    try:
        if packet_sniffer:
            packet_sniffer.stop_sniffing()
        capture_state['is_capturing'] = False
        socketio.emit('capture_stopped', {'message': 'Packet capture stopped'}, to=None)
        return jsonify({'status': 'success', 'message': 'Capture stopped'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Error: {str(e)}'})


@app.route('/api/clear-data', methods=['POST'])
def clear_data():
    """Clear captured data"""
    with capture_lock:
        capture_state['packets_captured'] = 0
        capture_state['protocols'] = defaultdict(int)
        capture_state['current_packets'] = []
        capture_state['source_ips'] = defaultdict(int)
        capture_state['suspicious_count'] = 0
        packet_analyzer.clear_packets()
        threat_detector.clear_packets()
    socketio.emit('data_cleared', {'message': 'Data cleared'}, to=None)
    return jsonify({'status': 'success', 'message': 'Data cleared'})


@app.route('/api/history/packets', methods=['GET'])
def get_packet_history():
    """Get historical packet logs from database"""
    limit = request.args.get('limit', 100, type=int)
    try:
        packets = db.get_packet_logs(limit=limit)
        packet_list = []
        for p in packets:
            packet_list.append({
                'id': p[0],
                'timestamp': p[1],
                'src_ip': p[2],
                'dst_ip': p[3],
                'protocol': p[4],
                'port': p[5],
                'info': p[6]
            })
        return jsonify({'status': 'success', 'packets': packet_list})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


@app.route('/api/history/threats', methods=['GET'])
def get_threat_history():
    """Get historical threat logs from database"""
    limit = request.args.get('limit', 100, type=int)
    try:
        threats = db.get_suspicious_activities(limit=limit)
        threat_list = []
        for t in threats:
            threat_list.append({
                'id': t[0],
                'timestamp': t[1],
                'type': t[2],
                'message': t[3],
                'source_ip': t[4]
            })
        return jsonify({'status': 'success', 'threats': threat_list})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


@app.route('/api/history/stats', methods=['GET'])
def get_history_stats():
    """Get statistics from historical data"""
    try:
        packets = db.get_packet_logs(limit=10000)
        threats = db.get_suspicious_activities(limit=10000)
        
        # Analyze packets by protocol
        protocols = defaultdict(int)
        for p in packets:
            protocol = p[4]  # protocol column
            protocols[protocol] = protocols.get(protocol, 0) + 1
        
        # Analyze threats by type
        threat_types = defaultdict(int)
        for t in threats:
            threat_type = t[2]  # type column
            threat_types[threat_type] = threat_types.get(threat_type, 0) + 1
        
        return jsonify({
            'status': 'success',
            'total_packets': len(packets),
            'total_threats': len(threats),
            'protocols': dict(protocols),
            'threat_types': dict(threat_types)
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

# WebSocket events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('connection_response', {'message': 'Connected to server'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')

@socketio.on('request_update')
def handle_request_update():
    """Send current state to client"""
    with capture_lock:
        emit('update_state', {
            'is_capturing': capture_state['is_capturing'],
            'packets_captured': capture_state['packets_captured'],
            'protocols': dict(capture_state['protocols']),
            'packets': capture_state['current_packets'][-20:],  # Last 20 packets
            'suspicious_count': capture_state['suspicious_count']
        })


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Run Flask app with SocketIO
    socketio.run(app, host='localhost', port=5000, debug=False, use_reloader=False)
