# 🏗️ Architecture Documentation

Deep dive into the technical architecture of Packet Sniffer & Traffic Analyzer.

---

## System Overview

```
┌──────────────────────────────────────────────────────────────┐
│                      CLIENT LAYER (Browser)                  │
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              Dashboard (HTML/CSS/JavaScript)           │ │
│  │                                                         │ │
│  │  • Live Packet Table  • Charts  • Alerts              │ │
│  │  • Controls           • History • Export              │ │
│  └──────────────────────┬────────────────────────────────┘ │
│                         │                                    │
│                    WebSocket                                │
│                         │                                    │
└──────────────────────────┼────────────────────────────────────┘
                           │
┌──────────────────────────┼────────────────────────────────────┐
│                    SERVER LAYER (Flask)                      │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Flask Application (app.py)               │  │
│  │  • REST API routes                                 │  │
│  │  • WebSocket event handlers                        │  │
│  │  • Threat detection orchestration                  │  │
│  └────────┬──────────────────┬────────────────────────┘  │
│           │                  │                             │
│    ┌──────▼────────┐  ┌──────▼────────┐                   │
│    │  Packet       │  │  Threat       │                   │
│    │  Sniffer      │  │  Detector     │                   │
│    │  (Scapy)      │  │  (Algorithm)  │                   │
│    └──────┬────────┘  └──────┬────────┘                   │
│           │                  │                             │
│    ┌──────▼──────────────────▼──────┐                     │
│    │  Packet Analyzer               │                     │
│    │  (Statistics & Protocol Breakdown)                   │
│    └──────┬───────────────────────┘                       │
│           │                                                │
│    ┌──────▼──────────────────────┐                        │
│    │  Database Layer (SQLite)     │                        │
│    │  • Packets table             │                        │
│    │  • Threats table             │                        │
│    │  • Queries & persistence     │                        │
│    └──────────────────────────────┘                        │
│                                                              │
└──────────────────────────────────────────────────────────────┘
                           │
┌──────────────────────────┼────────────────────────────────────┐
│                  CAPTURE LAYER (System)                       │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Network Adapter (Wi-Fi / Ethernet)                │  │
│  │  ↓ (Packets captured via Scapy/Npcap)             │  │
│  │  Packet Stream → Buffer → Callback → Analyzer     │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## Module Architecture

### 1. app.py (Main Application)
**Purpose**: Flask web server and orchestrator

**Responsibilities**:
- HTTP route handling
- WebSocket event management
- Packet capture orchestration
- State management
- Error handling

**Key Functions**:
- `on_packet_captured()` - Main callback for packet events
- Routes: `/api/start-capture`, `/api/stop-capture`, `/api/analytics`, etc.
- WebSocket: `@socketio.on('connect')`, `emit()` functions

**Thread Safety**: Uses `threading.Lock` (capture_lock)

### 2. packet_sniffer.py (Packet Capture)
**Purpose**: Scapy wrapper for packet capture

**Responsibilities**:
- Network interface initialization
- Packet capture thread management
- Packet parsing and extraction
- Callback invocation

**Key Classes**:
- `PacketSniffer` - Main sniffer class
- Methods: `start_sniffing()`, `stop_sniffing()`, `parse_packet()`

**Features**:
- Daemon threading for background capture
- Stop filter for graceful termination
- Protocol-specific field extraction

### 3. mock_sniffer.py (Test Data Generator)
**Purpose**: Realistic mock packet generation for testing

**Responsibilities**:
- Generate realistic packet data
- Simulate suspicious patterns
- Create network traffic simulation

**Patterns Generated**:
- 30% suspicious ports
- 40% port scanning sequences
- 25% ICMP traffic
- Random delays (0.3-1.0 seconds)

**Use**: When Npcap unavailable or testing

### 4. packet_analyzer.py (Statistics Engine)
**Purpose**: Analyze packets and generate statistics

**Responsibilities**:
- Protocol frequency tracking
- Top IP identification
- Port analysis
- Temporal statistics (PPS, duration)

**Key Functions**:
- `add_packet()` - Process new packet
- `get_statistics()` - Comprehensive stats
- `get_protocol_distribution()` - Protocol breakdown
- `get_top_source_ips()` - IP ranking

**Output**: Dict with protocols, IPs, statistics

### 5. threat_detector.py (Threat Detection)
**Purpose**: Identify suspicious network activity

**Responsibilities**:
- Port scanning detection
- ICMP sweep detection
- Suspicious port flagging
- Threat classification

**Detection Algorithms**:
1. **Port Scanning** - 3+ unique ports/15s window
2. **ICMP Sweep** - 5+ ICMP packets/source
3. **Suspicious Ports** - RDP (3389), SQL (1433), SMB (445)
4. **Rate Limiting** - Alert every 5th occurrence

**Threat Levels**:
- HIGH (🔴) - Port scanning, mass RDP attempts
- MEDIUM (🟡) - ICMP sweeps, SQL probes
- LOW (🔵) - Single suspicious port access

### 6. database.py (Persistence Layer)
**Purpose**: SQLite database operations

**Responsibilities**:
- Table initialization
- Packet logging
- Threat logging
- Historical queries

**Tables**:
```sql
suspicious_activities:
  - id (PK)
  - timestamp
  - threat_type
  - message
  - source_ip

packet_log:
  - id (PK)
  - timestamp
  - src_ip
  - dst_ip
  - protocol
  - port
  - info
```

**Key Methods**:
- `insert_packet()` - Log packet
- `insert_suspicious_activity()` - Log threat
- `get_suspicious_activities()` - Query threats
- `get_packet_logs()` - Query packets

### 7. exporter.py (Export Engine)
**Purpose**: Export data in multiple formats

**Responsibilities**:
- JSON/CSV export generation
- Data serialization
- File generation

**Export Types**:
- Packets (JSON/CSV)
- Threats (JSON/CSV)
- Statistics (JSON)

---

## Data Flow Architecture

### Packet Capture Flow
```
Network Adapter
    ↓
Scapy Sniffer (packet_sniffer.py)
    ↓
parse_packet() → Packet Info Dict
    ↓
on_packet_captured() callback
    ├→ Update capture_state
    ├→ PacketAnalyzer.add_packet()
    ├→ ThreatDetector.add_packet()
    ├→ Database.insert_packet()
    ├→ Check threats
    ├→ Database.insert_suspicious_activity()
    └→ socketio.emit('new_packet', ...) → WebSocket Broadcast
```

### Threat Detection Flow
```
Packet Received
    ↓
ThreatDetector analyzes
    ├→ Port Scanning Check
    │   ├→ Maintain detection_history per IP
    │   └→ If 3+ ports in 15s → THREAT
    │
    ├→ ICMP Sweep Check
    │   └→ If 5+ ICMP packets → THREAT
    │
    └→ Suspicious Port Check
        └→ If port in [3389, 1433, 445] → THREAT
            ↓
         Database.insert_suspicious_activity()
            ↓
         socketio.emit('suspicious_activity', ...) → Alert
```

### API Flow
```
Client HTTP Request
    ↓
Flask Route Handler
    ├→ Query data (in-memory or database)
    ├→ Format response (JSON)
    └→ Return response
    
WebSocket Emission Flow
    ↓
Server event (new_packet, threat, etc.)
    ├→ Format data
    ├→ socketio.emit(event, data, to=None)
    └→ Broadcast to all connected clients
```

---

## State Management

### In-Memory State (app.py)
```python
capture_state = {
    'is_capturing': False,           # Current capture status
    'packets_captured': 0,            # Total packets count
    'protocols': {},                  # Protocol distribution
    'current_packets': [],            # Last 50 packets
    'source_ips': {},                 # IP frequency
    'suspicious_count': 0             # Threat count
}
```

**Access**: Protected by `capture_lock` for thread safety

### Database State
Persistent storage for historical analysis:
- All captured packets with metadata
- All detected threats with severity
- Timestamp information for temporal analysis

### WebSocket Client State
```javascript
// Main tab
let socket = null;
let updatesEnabled = true;
let protocolChart = null;
let ipsChart = null;

// State bound to DOM elements
// <div id="stat-packets">
// <div id="stat-threats">
// etc.
```

---

## Threading & Concurrency

### Thread Architecture
```
┌─ Main Thread (Flask)
│  ├─ HTTP request handling
│  ├─ WebSocket coordination
│  └─ Database queries
│
├─ Packet Sniffer Thread (Daemon)
│  ├─ Continuous packet capture
│  ├─ Callback invocation
│  └─ Thread-safe state updates (via lock)
│
└─ Thread Lock (capture_lock)
   └─ Protects capture_state from race conditions
```

### Synchronization
- **Mutual Exclusion**: `threading.Lock()` for capture_state
- **Callback Pattern**: Async packet processing
- **Database Access**: SQLite automatic locking

### Potential Issues & Solutions
- Race conditions: Protected by lock
- Deadlocks: Lock acquired in single location
- Thread starvation: Daemon thread doesn't block main

---

## WebSocket Communication

### Event Protocol
```
Client → Server:
  {
    "type": "request_update",
    "data": {...}
  }

Server → Client (Broadcast):
  {
    "event": "new_packet",
    "data": {
      "src_ip": "192.168.1.1",
      "protocol": "TCP",
      ...
    }
  }
```

### Event Types
- **new_packet** - New packet captured
- **suspicious_activity** - Threat detected
- **capture_started** - Capture began
- **capture_stopped** - Capture stopped
- **data_cleared** - Data reset
- **update_state** - Current state snapshot

### Fallback Mechanism
- Primary: WebSocket
- Fallback: HTTP Long Polling (Socket.IO auto-negotiates)
- Reconnection: Automatic with exponential backoff

---

## Database Schema

### Suspicious Activities Table
```sql
CREATE TABLE suspicious_activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    threat_type TEXT NOT NULL,
    message TEXT NOT NULL,
    source_ip TEXT NOT NULL
);

CREATE INDEX idx_source_ip ON suspicious_activities(source_ip);
CREATE INDEX idx_timestamp ON suspicious_activities(timestamp);
```

### Packet Log Table
```sql
CREATE TABLE packet_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    src_ip TEXT,
    dst_ip TEXT,
    protocol TEXT,
    port INTEGER,
    info TEXT
);

CREATE INDEX idx_src_ip ON packet_log(src_ip);
CREATE INDEX idx_protocol ON packet_log(protocol);
```

### Query Patterns
- Latest N packets: `ORDER BY timestamp DESC LIMIT ?`
- Packets by protocol: `WHERE protocol = ?`
- Threats by IP: `WHERE source_ip = ?`
- Date range: `WHERE timestamp BETWEEN ? AND ?`

---

## API Design

### RESTful Endpoints
```
GET /api/status              → Capture state
GET /api/analytics           → Statistics
GET /api/threats             → Current threats
GET /api/history/packets     → Query packets
GET /api/history/threats     → Query threats

POST /api/start-capture      → Begin capture
POST /api/stop-capture       → Stop capture
POST /api/clear-data         → Reset data
```

### Request/Response Format
```json
{
  "status": "success|error",
  "data": {...},
  "message": "Optional message"
}
```

### WebSocket Messages
```
Emission: socketio.emit(event, data)
Listening: @socketio.on(event)
Broadcasting: socketio.emit(..., to=None)
```

---

## Frontend Architecture

### HTML Structure
```
index.html (336 lines)
├── base.html (inheritance)
│   ├── Navbar
│   └── Footer
├── Control Panel
│   ├── Start/Stop/Clear buttons
│   └── Export dropdown
├── Statistics Cards (4)
├── Charts Section
│   ├── Protocol Distribution
│   └── Top Source IPs
├── Live Packet Table
├── Alerts Section
├── History Tab
└── Scripts (main.js, socket.js)
```

### JavaScript Coordination
```
main.js (Update Coordinator)
├── setInterval: AJAX updates every 2-3s
├── setInterval: WebSocket emit every 1s
├── Pause when dropdown open
├── Resume when dropdown closed
└── Update DOM elements

socket.js (WebSocket Handler)
├── Connect/disconnect handling
├── new_packet → Add to table
├── suspicious_activity → Show alert
├── update_state → Refresh UI
└── Event listeners registration
```

### CSS Architecture
```
style.css (184 lines)
├── Bootstrap 5 base
├── Custom cards styling
├── Charts container
├── Table styling
├── Dropdown menu positioning
├── Tab navigation
├── Animation keyframes
├── Responsive breakpoints
└── Dark theme variables
```

---

## Error Handling & Logging

### Error Hierarchy
```python
try:
    # Operation
except Specific Exception:
    logger.error(f"Error: {e}")
    return error response
except Exception as e:
    logger.error(f"Unexpected: {e}")
    return 500 error
```

### Logging Points
- Packet capture errors
- Database operations
- Threat detection anomalies
- WebSocket failures
- API request errors

### Recovery Strategies
- Automatic reconnection (WebSocket)
- Graceful degradation (mock sniffer)
- Error response to client
- State consistency checks

---

## Security Architecture

### Input Validation
- Query parameters type-checked
- Database queries parameterized (SQL injection prevention)
- JSON payloads validated

### Authentication Layer
- None in current version
- Ready for middleware addition
- Session management available (Flask-Session)

### Data Security
- No plaintext sensitive data
- Database local access only
- HTTPS support ready (reverse proxy)
- CORS configured

---

## Scalability Considerations

### Current Limits
- Buffer: 500 packets in memory
- WebSocket: 60+ concurrent connections
- Capture: 1,000+ packets/second
- Database: 10,000+ historical records

### Optimization Opportunities
- Database indexing (already done)
- Query result caching
- Batch packet processing
- Vertical scaling (more RAM)
- Horizontal scaling (multiple servers + load balancer)

### Performance Monitoring
- PPS (packets per second) tracking
- Query time measurement
- WebSocket latency monitoring
- Memory usage tracking

---

## Deployment Considerations

### Environment Configuration
```
Development:
- DEBUG=True
- Mock sniffer
- Full logging

Production:
- DEBUG=False
- Real sniffer
- Error logging only
```

### Infrastructure Requirements
- Python 3.8+ runtime
- 512MB+ RAM
- Network interface access
- Disk for database

### Scaling Architecture
```
Single Server (current)
    ↓
Load Balancer
    ├→ App Server 1
    ├→ App Server 2
    └→ App Server N
         ↓
    Shared Database (PostgreSQL)
    Message Queue (Redis)
    External Storage
```

---

## Development Workflow

### Module Dependency Graph
```
app.py (main)
├→ packet_sniffer.py OR mock_sniffer.py
├→ packet_analyzer.py
├→ threat_detector.py
├→ database.py
└→ exporter.py

templates/
├→ base.html
└→ index.html

static/
├→ css/style.css
├→ js/main.js
└→ js/socket.js
```

### Testing Strategy
- Unit tests for packet parsing
- Integration tests for database
- UI tests for WebSocket communication
- Load tests for performance
- Security tests for vulnerabilities

---

## Future Architecture Enhancements

### Potential Improvements
1. **Microservices**: Separate sniffer, analyzer, database
2. **Message Queue**: Async packet processing (RabbitMQ)
3. **Caching Layer**: Redis for frequent queries
4. **API Gateway**: Centralized request routing
5. **Machine Learning**: Anomaly detection enhancement
6. **Geolocation**: IP location tracking
7. **Authentication**: User accounts and permissions
8. **Metrics Export**: Prometheus-compatible endpoint

---

## Documentation Files

- **README.md** - Complete user guide
- **SETUP_GUIDE.md** - Quick installation
- **FEATURES.md** - Feature showcase
- **PROJECT_PLAN.md** - Development timeline
- **ARCHITECTURE.md** - This file

---

**Last Updated**: January 16, 2026  
**Version**: 1.0.0

For implementation details, review source code inline comments.
