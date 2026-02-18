// Attendance logs page functionality
document.addEventListener('DOMContentLoaded', function () {
    const refreshBtn = document.getElementById('refreshBtn');
    const applyFiltersBtn = document.getElementById('applyFilters');
    const exportBtn = document.getElementById('exportBtn');

    refreshBtn.addEventListener('click', loadAttendance);
    applyFiltersBtn.addEventListener('click', loadAttendance);
    exportBtn.addEventListener('click', exportAttendance);

    // Load attendance on page load
    loadAttendance();
    loadStats();
});

async function loadAttendance() {
    try {
        const response = await fetch('/api/attendance/recent?limit=100');
        const records = await response.json();

        const tbody = document.getElementById('attendanceTableBody');

        if (records.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No attendance records found</td></tr>';
            return;
        }

        tbody.innerHTML = records.map(record => {
            const date = new Date(record.timestamp);
            return `
                <tr>
                    <td>${record.name}</td>
                    <td>${record.email}</td>
                    <td>${date.toLocaleDateString()}</td>
                    <td>${date.toLocaleTimeString()}</td>
                    <td><span class="badge badge-success">Present</span></td>
                </tr>
            `;
        }).join('');
    } catch (error) {
        console.error('Error loading attendance:', error);
    }
}

async function loadStats() {
    try {
        const response = await fetch('/api/attendance/today');
        const data = await response.json();
        document.getElementById('todayCount').textContent = data.count || 0;

        // For now, use same count for week and month (can be enhanced later)
        document.getElementById('weekCount').textContent = data.count || 0;
        document.getElementById('monthCount').textContent = data.count || 0;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

function exportAttendance() {
    alert('📥 Export functionality coming soon!\n\nThis will allow you to export attendance records as CSV or Excel.');
}
