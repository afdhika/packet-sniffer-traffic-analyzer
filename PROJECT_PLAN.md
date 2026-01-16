# Packet Sniffer & Traffic Analyzer - Project Plan

## Project Overview
Portfolio project: Network packet analyzer dengan web interface (Flask) yang bisa capture HTTP/DNS/TCP packets, analisis protokol dominan, dan deteksi aktivitas mencurigakan (port scanning).

**Target**: Impressive portfolio project + learning Flask + Scapy integration

---

## Tech Stack
- **Backend**: Python 3.8+
- **Web Framework**: Flask
- **Packet Capture**: Scapy library
- **Frontend**: HTML/CSS/JavaScript (Bootstrap/TailwindCSS)
- **Real-time Updates**: Flask-SocketIO (WebSocket)
- **Data Visualization**: Chart.js atau Plotly
- **Database**: SQLite (untuk log aktivitas mencurigakan)
- **Server**: Laragon (Apache/PHP bisa diabaikan, Flask jalan sendiri di port 5000)

---

## Project Structure
```
packet-sniffer/
├── app.py                 # Main Flask app
├── config.py              # Configuration
├── requirements.txt       # Dependencies
├── .env                   # Environment variables
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── main.js
│   │   └── socket.js      # WebSocket client
│   └── img/
├── templates/
│   ├── base.html          # Base template
│   ├── index.html         # Dashboard
│   ├── packets.html       # Packet detail view
│   └── stats.html         # Statistics
├── modules/
│   ├── packet_sniffer.py   # Scapy wrapper
│   ├── packet_analyzer.py  # Analysis logic
│   ├── threat_detector.py  # Deteksi mencurigakan
│   └── database.py         # SQLite handler
└── logs/
    └── suspicious_activity.log
```

---

## Core Features

### 1. **Packet Capture & Display**
- Capture packets real-time dari network interface
- Display: Source/Dest IP, Port, Protocol, Payload preview
- Filter by protocol (HTTP, DNS, TCP, UDP, ICMP)
- Live update di frontend via WebSocket

### 2. **Protocol Analysis**
- Count & visualize top protocols
- Breakdown by packet type
- Statistics: total packets, bytes transferred, duration
- Graph/chart display

### 3. **Threat Detection**
- **Port Scanning**: Detect multiple SYN/RST packets dari satu source ke multiple ports
- **Suspicious Activity**: Log destinations yang tidak umum
- Flag & highlight potential threats
- Export suspicious activity log

### 4. **Dashboard UI**
- Live packet stream
- Protocol statistics (pie chart)
- Top IPs (source/destination)
- Alerts/warnings section
- Control buttons: Start/Stop capture, Clear data, Export

### 5. **Export & Reporting**
- Export packets ke JSON/CSV
- Export suspicious activity log
- Simple timestamp + details

---

## Implementation Steps

### Phase 1: Setup & Core Infrastructure
- [ ] Create project structure
- [ ] Setup Flask app + configuration
- [ ] Install dependencies (Scapy, Flask-SocketIO, etc)
- [ ] Basic Flask app structure dengan templates

### Phase 2: Packet Capture Module
- [ ] Create `packet_sniffer.py` - Scapy wrapper untuk capture packets
- [ ] Handle Windows Npcap/WinPcap requirement
- [ ] Filter packets (HTTP, DNS, TCP)
- [ ] Parse packet data (headers, payload)

### Phase 3: Analysis Module
- [ ] Create `packet_analyzer.py` - analisis protokol dominan
- [ ] Statistics calculation (counts, aggregation)
- [ ] Data structure untuk store packet info

### Phase 4: Threat Detection
- [ ] Create `threat_detector.py` - port scanning detection
- [ ] Heuristic untuk deteksi suspicious activity
- [ ] Database storage untuk suspicious logs
- [ ] Alert mechanism

### Phase 5: Web Interface - Backend
- [ ] Flask routes setup
- [ ] WebSocket setup (Flask-SocketIO) untuk live updates
- [ ] API endpoints (start/stop capture, get stats, export)
- [ ] Database integration (SQLite)

### Phase 6: Web Interface - Frontend
- [ ] Base HTML template + styling
- [ ] Dashboard UI dengan sections (packets, stats, alerts)
- [ ] Chart.js/Plotly untuk visualisasi
- [ ] WebSocket client untuk real-time updates
- [ ] Control buttons & interactions

### Phase 7: Testing & Polish
- [ ] Test packet capture accuracy
- [ ] Test threat detection
- [ ] UI/UX refinement
- [ ] Performance optimization
- [ ] Error handling & edge cases

### Phase 8: Deployment & Documentation
- [ ] Create README dengan setup instructions
- [ ] Dokumentasi features
- [ ] Guide untuk run di Laragon
- [ ] Demo/screenshots untuk portfolio

---

## Key Considerations

### Windows Compatibility
- Scapy di Windows butuh Npcap atau WinPcap
- Admin privileges diperlukan untuk packet capture
- Document instalasi Npcap di README

### Real-time Architecture
- Flask-SocketIO untuk push updates ke frontend
- Background thread untuk packet capture (non-blocking)
- Queue data antara capture thread & WebSocket sender

### Performance
- Limit packet buffer (jangan store semua packets, hanya recent N packets)
- Aggregated statistics untuk performa
- Optimize database queries

### Security
- Don't expose sensitive packet data
- Validate filter inputs
- Rate limit API endpoints

---

## Dependencies to Install
```
flask==2.3.0
flask-socketio==5.3.0
python-socketio==5.9.0
scapy==2.5.0
python-dotenv==1.0.0
```

---

## Next Steps
1. Confirm plan dengan user
2. Setup project structure & virtual environment
3. Start implementation dari Phase 1

---

## Portfolio Value
✅ Full-stack (Python backend + web frontend)  
✅ Real-time features (WebSocket)  
✅ System-level programming (packet capture)  
✅ Data analysis & visualization  
✅ Security/networking knowledge  
✅ Professional deployment setup  
