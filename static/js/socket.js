// Initialize Socket.IO connection
const socket = io();

// Connection events
socket.on('connect', function() {
    console.log('Connected to server');
    updateStatusIndicator(true);
});

socket.on('disconnect', function() {
    console.log('Disconnected from server');
    updateStatusIndicator(false);
});

socket.on('connection_response', function(data) {
    console.log('Server response:', data);
});

// Capture events
socket.on('capture_started', function(data) {
    console.log(data.message);
    document.getElementById('btn-start').disabled = true;
    document.getElementById('btn-stop').disabled = false;
});

socket.on('capture_stopped', function(data) {
    console.log(data.message);
    document.getElementById('btn-start').disabled = false;
    document.getElementById('btn-stop').disabled = true;
});

socket.on('data_cleared', function(data) {
    console.log(data.message);
    clearPacketsTable();
});

// Update state
socket.on('update_state', function(data) {
    updateDashboard(data);
});

// Receive new packet
socket.on('new_packet', function(data) {
    addPacketToTable(data);
});

// Receive suspicious activity
socket.on('suspicious_activity', function(data) {
    console.log('Suspicious activity detected:', data);
    addAlert({
        type: data.type.toUpperCase(),
        message: data.message,
        severity: data.severity,
        source_ip: data.source_ip
    });
});

// Status indicator update
function updateStatusIndicator(connected) {
    const indicator = document.getElementById('status-indicator');
    if (connected) {
        indicator.innerHTML = '<span class="badge bg-success">Online</span>';
    } else {
        indicator.innerHTML = '<span class="badge bg-danger">Offline</span>';
    }
}

// Update dashboard
function updateDashboard(data) {
    // Update stats
    document.getElementById('stat-packets').textContent = data.packets_captured || 0;
    document.getElementById('stat-ips').textContent = Object.keys(data.packets || {}).length || 0;
    document.getElementById('stat-protocols').textContent = Object.keys(data.protocols || {}).length || 0;

    // Update protocol chart
    if (window.protocolChart && data.protocols) {
        window.protocolChart.data.labels = Object.keys(data.protocols);
        window.protocolChart.data.datasets[0].data = Object.values(data.protocols);
        window.protocolChart.update();
    }

    // Update packets table
    if (data.packets && data.packets.length > 0) {
        const tbody = document.querySelector('#packets-table tbody');
        tbody.innerHTML = '';
        data.packets.forEach(packet => {
            addPacketToTable(packet);
        });
    }
}

// Add packet to table
function addPacketToTable(packet) {
    const tbody = document.querySelector('#packets-table tbody');
    
    // Remove "no packets" message if exists
    if (tbody.querySelector('tr.text-muted')) {
        tbody.innerHTML = '';
    }

    const row = document.createElement('tr');
    row.innerHTML = `
        <td><small>${packet.time || new Date().toLocaleTimeString()}</small></td>
        <td><code>${packet.src_ip || 'N/A'}</code></td>
        <td><code>${packet.dst_ip || 'N/A'}</code></td>
        <td><span class="badge bg-primary">${packet.protocol || 'UNKNOWN'}</span></td>
        <td>${packet.port || '-'}</td>
        <td><small>${packet.info || ''}</small></td>
    `;
    
    tbody.insertBefore(row, tbody.firstChild);
    
    // Keep only last 50 packets visible
    while (tbody.children.length > 50) {
        tbody.removeChild(tbody.lastChild);
    }
}

// Add alert
function addAlert(alert) {
    const container = document.getElementById('alerts-container');
    
    if (container.querySelector('.text-muted')) {
        container.innerHTML = '';
    }

    // Determine alert color based on severity
    let alertClass = 'alert-warning';  // Default
    let alertIcon = '⚠️';
    
    if (alert.severity === 'HIGH') {
        alertClass = 'alert-danger';
        alertIcon = '🚨';
    } else if (alert.severity === 'MEDIUM') {
        alertClass = 'alert-warning';
        alertIcon = '⚠️';
    } else if (alert.severity === 'LOW') {
        alertClass = 'alert-info';
        alertIcon = 'ℹ️';
    }

    const alertDiv = document.createElement('div');
    alertDiv.className = `alert ${alertClass} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        <strong>${alertIcon} ${alert.type}</strong> - ${alert.message}
        ${alert.source_ip ? `<br><small>Source: ${alert.source_ip}</small>` : ''}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    container.insertBefore(alertDiv, container.firstChild);

    // Auto-remove old alerts (keep only 15)
    const alerts = container.querySelectorAll('.alert');
    for (let i = 15; i < alerts.length; i++) {
        alerts[i].remove();
    }
}

// Clear packets table
function clearPacketsTable() {
    const tbody = document.querySelector('#packets-table tbody');
    tbody.innerHTML = '<tr class="text-muted"><td colspan="6" class="text-center">Waiting for packets...</td></tr>';
    
    document.getElementById('stat-packets').textContent = '0';
    document.getElementById('stat-ips').textContent = '0';
    document.getElementById('stat-protocols').textContent = '0';
    document.getElementById('stat-suspicious').textContent = '0';
}
