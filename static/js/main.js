// Main JavaScript file
console.log('Main JS loaded');

let updatesEnabled = true;

// Pause updates when export dropdown opens
document.addEventListener('show.bs.dropdown', function(e) {
    if (e.target.querySelector('[data-bs-toggle="dropdown"]')) {
        updatesEnabled = false;
        document.body.classList.add('dropdown-open');  // Disable card hover animations
        console.log('Updates paused');
    }
});

// Resume updates when dropdown closes
document.addEventListener('hide.bs.dropdown', function(e) {
    if (e.target.querySelector('[data-bs-toggle="dropdown"]')) {
        updatesEnabled = true;
        document.body.classList.remove('dropdown-open');  // Re-enable card hover animations
        console.log('Updates resumed');
    }
});

// Auto-request updates every 1 second - respects updatesEnabled
setInterval(function() {
    if (socket.connected && updatesEnabled) {
        socket.emit('request_update');
    }
}, 1000);

// Fetch analytics every 2 seconds - respects updatesEnabled
setInterval(function() {
    if (document.querySelector('#stat-packets') && updatesEnabled) {
        fetch('/api/analytics')
            .then(r => r.json())
            .then(data => {
                // Update detailed stats
                document.getElementById('stat-packets').textContent = data.total_packets || 0;
                document.getElementById('stat-pps').textContent = (data.packets_per_second || 0) + ' pps';
                document.getElementById('stat-ips').textContent = data.unique_sources || 0;
                document.getElementById('stat-protocols').textContent = Object.keys(data.protocols || {}).length || 0;
                document.getElementById('stat-duration').textContent = 'Duration: ' + (data.capture_duration || 0) + 's';
            })
            .catch(e => console.log('Analytics error:', e));
    }
}, 2000);

// Fetch threats - respects updatesEnabled
setInterval(function() {
    if (document.querySelector('#stat-suspicious') && updatesEnabled) {
        fetch('/api/threats')
            .then(r => r.json())
            .then(data => {
                document.getElementById('stat-suspicious').textContent = data.total_threats || 0;
            })
            .catch(e => console.log('Threats error:', e));
    }
}, 3000);

// Clear data function
function clearData() {
    if (confirm('Clear all captured data?')) {
        fetch('/api/clear-data', { method: 'POST' })
            .then(r => r.json())
            .then(data => console.log(data));
    }
}
