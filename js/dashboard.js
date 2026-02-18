// Dashboard page functionality
document.addEventListener('DOMContentLoaded', async function () {
    // Load stats
    await loadStats();
    await loadRecentActivity();

    // Refresh button
    const refreshBtn = document.getElementById('refreshActivity');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', loadRecentActivity);
    }

    // Auto-refresh stats every 30 seconds
    setInterval(loadStats, 30000);
});

async function loadStats() {
    try {
        // Get today's count
        const todayResponse = await fetch('/api/attendance/today');
        const todayData = await todayResponse.json();
        document.getElementById('todayCount').textContent = todayData.count || 0;

        // Get users count
        const usersResponse = await fetch('/api/users');
        const usersData = await usersResponse.json();
        document.getElementById('userCount').textContent = usersData.length || 0;

        // Get latency stats
        const statsResponse = await fetch('/api/latency/stats');
        const statsData = await statsResponse.json();
        if (statsData.avg_speedup) {
            document.getElementById('avgSpeedup').textContent = statsData.avg_speedup.toFixed(1) + 'x';
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

async function loadRecentActivity() {
    try {
        const response = await fetch('/api/attendance/recent?limit=10');
        const data = await response.json();

        const activityFeed = document.getElementById('activityFeed');
        if (data.length === 0) {
            activityFeed.innerHTML = `
                <div class="activity-item">
                    <div class="activity-icon">ℹ️</div>
                    <div class="activity-content">
                        <div class="activity-title">No recent activity</div>
                        <div class="activity-time">Start by registering users</div>
                    </div>
                </div>
            `;
            return;
        }

        activityFeed.innerHTML = data.map(record => `
            <div class="activity-item">
                <div class="activity-icon">✅</div>
                <div class="activity-content">
                    <div class="activity-title">${record.name} marked attendance</div>
                    <div class="activity-time">${formatTime(record.timestamp)}</div>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading activity:', error);
    }
}

function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;

    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return Math.floor(diff / 60000) + ' minutes ago';
    if (diff < 86400000) return Math.floor(diff / 3600000) + ' hours ago';
    return date.toLocaleDateString();
}
