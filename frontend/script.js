const API_URL = "http://localhost:5050/stats";

function formatBytes(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024, sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

async function fetchStats() {
    try {
        const res = await fetch(API_URL);
        const data = await res.json();

        const grid = document.getElementById('stat-grid');
        grid.innerHTML = '';

        const clientIds = Object.keys(data);
        if (clientIds.length === 0) {
            grid.innerHTML = '<p>No clients online.</p>';
            return;
        }

        clientIds.forEach(clientId => {
            const stats = data[clientId];

            // Wrapper für einen Client
            let clientHTML = `
                <div class="stat-card">
                    <h3>${clientId} - CPU</h3>
                    <p>${stats.cpu} %</p>
                </div>
                <div class="stat-card">
                    <h3>${clientId} - Memory</h3>
                    <p>${stats.memory.percent} %<br>
                    <small>${formatBytes(stats.memory.used)} / ${formatBytes(stats.memory.total)}</small></p>
                </div>
            `;

            // Alle Disks dynamisch durchgehen
            if (stats.disks) {
                Object.entries(stats.disks).forEach(([diskName, diskStats]) => {
                    clientHTML += `
                        <div class="stat-card">
                            <h3>${clientId} - Disk (${diskName})</h3>
                            <p>${diskStats.percent} %<br>
                            <small>${formatBytes(diskStats.used)} / ${formatBytes(diskStats.total)}</small></p>
                        </div>
                    `;
                });
            }

            clientHTML += `
                <div class="stat-card">
                    <h3>${clientId} - Network</h3>
                    <p><small>Sent:</small> ${formatBytes(stats.network.sent)}<br>
                    <small>Recv:</small> ${formatBytes(stats.network.recv)}</p>
                </div>
            `;

            grid.innerHTML += clientHTML;
        });
    } catch (e) {
        document.getElementById('stat-grid').innerHTML = "<p>Error loading stats.</p>";
    }
}

function showSpinner() {
    document.getElementById('stat-grid').innerHTML = `
        <div class="stat-card"><span class="spinner"></span></div>
        <div class="stat-card"><span class="spinner"></span></div>
        <div class="stat-card"><span class="spinner"></span></div>
        <div class="stat-card"><span class="spinner"></span></div>
    `;
}

window.addEventListener('DOMContentLoaded', () => {
    showSpinner();
    fetchStats();
    setInterval(fetchStats, 3000);
});