// Settings page functionality
document.addEventListener('DOMContentLoaded', function () {
    const saveBtn = document.getElementById('saveSettings');
    const refreshBtn = document.getElementById('refreshUsers');
    const thresholdInput = document.getElementById('threshold');
    const thresholdValue = document.getElementById('thresholdValue');

    saveBtn.addEventListener('click', saveSettings);
    refreshBtn.addEventListener('click', loadUsers);

    // Update threshold display
    thresholdInput.addEventListener('input', function () {
        thresholdValue.textContent = this.value + '%';
    });

    // Load users on page load
    loadUsers();
});

function saveSettings() {
    const deviceId = document.getElementById('deviceId').value;
    const syncInterval = document.getElementById('syncInterval').value;
    const cloudSync = document.getElementById('cloudSync').checked;
    const cameraResolution = document.getElementById('cameraResolution').value;
    const threshold = document.getElementById('threshold').value;

    // Save to localStorage (can be enhanced to save to backend)
    const settings = {
        deviceId,
        syncInterval,
        cloudSync,
        cameraResolution,
        threshold
    };

    localStorage.setItem('edgeAttendSettings', JSON.stringify(settings));

    alert('✅ Settings saved successfully!\n\nNote: Some settings may require a server restart to take effect.');
}

async function loadUsers() {
    try {
        const response = await fetch('/api/users');
        const users = await response.json();

        const tbody = document.getElementById('usersTableBody');

        if (users.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No users registered</td></tr>';
            return;
        }

        tbody.innerHTML = users.map(user => `
            <tr>
                <td>${user.id}</td>
                <td>${user.name}</td>
                <td>${user.email}</td>
                <td>${formatDate(user.created_at)}</td>
                <td>
                    <button class="btn btn-sm" onclick="deleteUser(${user.id})" style="background: var(--color-danger); color: white;">
                        🗑️ Delete
                    </button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

function deleteUser(userId) {
    if (confirm('Are you sure you want to delete this user?\n\nThis will remove their face encoding permanently.')) {
        alert('🚧 Delete functionality coming soon!\n\nThis will remove the user and their face encoding from the local database.');
    }
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
}
