// Analytics page functionality
let latencyChart = null;
const startTime = Date.now();

document.addEventListener('DOMContentLoaded', function () {
    const refreshBtn = document.getElementById('refreshStats');
    refreshBtn.addEventListener('click', () => {
        loadAnalytics();
        loadSystemHealth();
    });

    // Load analytics on page load
    loadAnalytics();
    loadSystemHealth();

    // Auto-refresh every 10 seconds
    setInterval(() => {
        loadAnalytics();
        loadSystemHealth();
    }, 10000);

    // Update uptime every second
    setInterval(updateUptime, 1000);
});

function updateUptime() {
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    const h = Math.floor(elapsed / 3600);
    const m = Math.floor((elapsed % 3600) / 60);
    const s = elapsed % 60;
    const uptimeEl = document.getElementById('uptime');
    if (uptimeEl) {
        uptimeEl.textContent = `${h}h ${m}m ${s}s`;
    }
}

async function loadAnalytics() {
    try {
        const response = await fetch('/api/latency/stats');
        const stats = await response.json();

        // API returns: { local: { mean, median, min, max, count }, cloud: { ... }, speedup }
        const local = stats.local || {};
        const cloud = stats.cloud || {};
        const speedup = stats.speedup || 0;

        // Update top stat cards
        document.getElementById('avgLocal').textContent =
            local.mean ? local.mean.toFixed(2) + ' ms' : '-- ms';
        document.getElementById('avgCloud').textContent =
            cloud.mean ? cloud.mean.toFixed(2) + ' ms' : '-- ms';
        document.getElementById('avgSpeedup').textContent =
            speedup ? speedup.toFixed(1) + 'x' : '--x';

        // Update detailed stats table
        document.getElementById('localAvg').textContent =
            local.mean ? local.mean.toFixed(2) + ' ms' : '-- ms';
        document.getElementById('cloudAvg').textContent =
            cloud.mean ? cloud.mean.toFixed(2) + ' ms' : '-- ms';
        document.getElementById('localMin').textContent =
            local.min ? local.min.toFixed(2) + ' ms' : '-- ms';
        document.getElementById('cloudMin').textContent =
            cloud.min ? cloud.min.toFixed(2) + ' ms' : '-- ms';
        document.getElementById('localMax').textContent =
            local.max ? local.max.toFixed(2) + ' ms' : '-- ms';
        document.getElementById('cloudMax').textContent =
            cloud.max ? cloud.max.toFixed(2) + ' ms' : '-- ms';

        // Update chart
        updateLatencyChart(local, cloud);

    } catch (error) {
        console.error('Error loading analytics:', error);
    }
}

function updateLatencyChart(local, cloud) {
    const canvas = document.getElementById('latencyChart');
    if (!canvas) return;

    const data = {
        labels: ['Average', 'Minimum', 'Maximum', 'Median'],
        datasets: [
            {
                label: 'Local (Edge)',
                data: [
                    local.mean ? parseFloat(local.mean.toFixed(2)) : 0,
                    local.min ? parseFloat(local.min.toFixed(2)) : 0,
                    local.max ? parseFloat(local.max.toFixed(2)) : 0,
                    local.median ? parseFloat(local.median.toFixed(2)) : 0,
                ],
                backgroundColor: 'rgba(99, 179, 237, 0.8)',
                borderColor: 'rgba(99, 179, 237, 1)',
                borderWidth: 2,
                borderRadius: 6,
            },
            {
                label: 'Cloud (Simulated)',
                data: [
                    cloud.mean ? parseFloat(cloud.mean.toFixed(2)) : 0,
                    cloud.min ? parseFloat(cloud.min.toFixed(2)) : 0,
                    cloud.max ? parseFloat(cloud.max.toFixed(2)) : 0,
                    cloud.median ? parseFloat(cloud.median.toFixed(2)) : 0,
                ],
                backgroundColor: 'rgba(252, 129, 74, 0.8)',
                borderColor: 'rgba(252, 129, 74, 1)',
                borderWidth: 2,
                borderRadius: 6,
            }
        ]
    };

    if (latencyChart) {
        latencyChart.data = data;
        latencyChart.update();
    } else {
        latencyChart = new Chart(canvas, {
            type: 'bar',
            data: data,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: { color: '#e2e8f0', font: { size: 13 } }
                    },
                    tooltip: {
                        callbacks: {
                            label: ctx => ` ${ctx.dataset.label}: ${ctx.parsed.y} ms`
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: { color: '#a0aec0' },
                        grid: { color: 'rgba(255,255,255,0.05)' }
                    },
                    y: {
                        ticks: {
                            color: '#a0aec0',
                            callback: v => v + ' ms'
                        },
                        grid: { color: 'rgba(255,255,255,0.05)' }
                    }
                }
            }
        });
    }
}

async function loadSystemHealth() {
    try {
        const response = await fetch('/api/health');
        const health = await response.json();

        document.getElementById('cameraStatus').textContent =
            health.camera_active ? 'Active ✅' : 'Inactive ❌';
        document.getElementById('knownFaces').textContent =
            health.known_faces !== undefined ? health.known_faces : 0;
        document.getElementById('deviceId').textContent =
            health.device_id || 'Unknown';
    } catch (error) {
        console.error('Error loading system health:', error);
    }
}
