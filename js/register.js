// Register page functionality
document.addEventListener('DOMContentLoaded', function () {
    const registerForm = document.getElementById('registerForm');
    const refreshBtn = document.getElementById('refreshUsers');

    registerForm.addEventListener('submit', handleRegister);
    refreshBtn.addEventListener('click', loadUsers);

    // Load users on page load
    loadUsers();
});

async function handleRegister(e) {
    e.preventDefault();

    const name = document.getElementById('userName').value;
    const email = document.getElementById('userEmail').value;

    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name, email })
        });

        const data = await response.json();

        if (response.ok) {
            alert('✅ User registered successfully!\n\nFace encoding stored locally.');
            document.getElementById('registerForm').reset();
            loadUsers();
        } else {
            alert('❌ Error: ' + (data.error || 'Registration failed'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Error registering user');
    }
}

async function loadUsers() {
    try {
        const response = await fetch('/api/users');
        const users = await response.json();

        const tbody = document.getElementById('usersTableBody');

        if (users.length === 0) {
            tbody.innerHTML = '<tr><td colspan="3" class="empty-state">No users registered yet</td></tr>';
            return;
        }

        tbody.innerHTML = users.map(user => `
            <tr>
                <td>${user.name}</td>
                <td>${user.email}</td>
                <td>${formatDate(user.created_at)}</td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
}
