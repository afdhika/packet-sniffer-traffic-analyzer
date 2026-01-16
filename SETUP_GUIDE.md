# ⚡ Quick Setup Guide

**Get the Packet Sniffer running in 5 minutes!**

---

## 🖥️ Windows Setup

### Prerequisites
- Python 3.8+ installed
- Administrator access

### Step-by-Step

```powershell
# 1. Navigate to project
cd "c:\laragon\www\Packet Sniffer & Traffic Analyzer"

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create .env file (copy from below)
# See section: Configuration below

# 6. Run application
python app.py

# 7. Open browser
# http://localhost:5000
```

---

## 🐧 Linux Setup

```bash
# 1. Navigate to project
cd /path/to/Packet Sniffer

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create .env file (see Configuration)

# 6. Run with sudo (needed for packet capture)
sudo python app.py

# 7. Open browser: http://localhost:5000
```

---

## 🍎 macOS Setup

```bash
# 1. Navigate to project
cd /path/to/Packet Sniffer

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create .env file

# 6. Run with sudo
sudo python app.py

# 7. Open: http://localhost:5000
```

---

## ⚙️ Configuration

### Create .env File

Create a file named `.env` in the project root with:

```env
FLASK_ENV=development
FLASK_DEBUG=False
SECRET_KEY=your-secure-key-here-12345
NETWORK_INTERFACE=Wi-Fi
USE_MOCK_SNIFFER=True
MAX_PACKET_BUFFER=500
```

### Network Interface Names

Find your interface name:

**Windows:**
```powershell
python -c "from scapy.arch import get_windows_if_list; print([i['name'] for i in get_windows_if_list()])"
```

**Linux:**
```bash
ip link show
# Look for: eth0, wlan0, etc.
```

**macOS:**
```bash
ifconfig
# Look for: en0, en1, etc.
```

---

## 🚀 Running the Application

### Start
```bash
python app.py
```

### Access
```
http://localhost:5000
```

### Stop
```
Press Ctrl+C in terminal
```

---

## 🧪 Test Mode vs Real Capture

### Mock Mode (Recommended for Testing)
```env
USE_MOCK_SNIFFER=True
```
- No admin privileges needed
- Realistic test data generated
- Perfect for learning and demos

### Real Packet Capture
```env
USE_MOCK_SNIFFER=False
```
- Requires Npcap (Windows) or root (Linux/macOS)
- Actual network packet capture
- For production monitoring

---

## 🪟 Windows Npcap Installation

1. **Download**: https://nmap.org/npcap/
2. **Run installer** with admin privileges
3. **Select**: "Install Npcap in WinPcap API-compatible Mode"
4. **Restart** computer
5. **Run Python** in Administrator mode

---

## 🐛 Common Issues

### Issue: "Port 5000 already in use"
Edit `app.py` last line:
```python
socketio.run(app, host='localhost', port=5001, debug=False, use_reloader=False)
```

### Issue: "No packets captured"
- Verify network interface in .env matches output from commands above
- Use `USE_MOCK_SNIFFER=True` for testing
- Check Npcap installation (Windows)

### Issue: "ModuleNotFoundError"
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Permission Denied
```bash
# Run with sudo (Linux/macOS)
sudo python app.py
```

---

## 📊 First Test

1. **Start capture**: Click "Start Capture" button
2. **Wait 5 seconds**: Packets should appear
3. **Check dashboard**: Stats should update
4. **View history**: Click "History" tab → "Load Packet History"
5. **Stop**: Click "Stop Capture"

---

## 📱 Access Dashboard

- **Local**: http://localhost:5000
- **Same Network**: http://<your-ip>:5000
- **Remote**: Not recommended (add authentication first)

---

## 🔐 Production Deployment

Before deploying:

1. ✅ Set `FLASK_DEBUG=False`
2. ✅ Generate secure `SECRET_KEY`
3. ✅ Use HTTPS/SSL
4. ✅ Add reverse proxy (Nginx)
5. ✅ Use WSGI server (Gunicorn)
6. ✅ Enable authentication
7. ✅ Setup monitoring/logging

---

## 📚 Next Steps

1. Read main **README.md** for full documentation
2. Review **PROJECT_PLAN.md** for architecture
3. Explore dashboard features
4. Try exporting data
5. Browse history

---

## 💡 Tips

- Use mock mode for development
- Set `FLASK_DEBUG=False` for stability
- Monitor database size for long captures
- Regular backups of packet_sniffer.db
- Check browser F12 console for errors

---

## ✅ You're All Set!

Start with mock mode and explore the dashboard. Happy analyzing! 🎉

---

**Need help?** See README.md → Troubleshooting section
