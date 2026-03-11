document.addEventListener('DOMContentLoaded', async () => {
    const navLinks = document.querySelector('.nav-links');
    if (!navLinks) return;

    try {
        const response = await fetch('/api/auth/current_user');
        const user = await response.json();

        // Remove old login button if exists
        const oldLoginBtn = document.querySelector('nav .btn-secondary, nav .btn-primary');
        if (oldLoginBtn && oldLoginBtn.innerText.includes('Farmer Login')) {
            oldLoginBtn.remove();
        }

        if (user.logged_in) {
            // Update nav for logged in user
            const dashboardItem = document.createElement('li');
            dashboardItem.innerHTML = `<a href="farmer_dashboard.html" style="color: var(--primary); font-weight: 600;">📊 My Dashboard</a>`;
            navLinks.appendChild(dashboardItem);

            const logoutBtn = document.createElement('a');
            logoutBtn.href = '/api/auth/logout';
            logoutBtn.className = 'btn btn-secondary';
            logoutBtn.style.padding = '8px 15px';
            logoutBtn.style.marginLeft = '20px';
            logoutBtn.innerText = 'Logout';
            document.querySelector('nav').appendChild(logoutBtn);
        } else {
            // Show login button
            const loginBtn = document.createElement('a');
            loginBtn.href = 'login.html';
            loginBtn.className = 'btn btn-secondary';
            loginBtn.style.padding = '10px 20px';
            loginBtn.innerText = 'Farmer Login';
            document.querySelector('nav').appendChild(loginBtn);
        }
    } catch (err) {
        console.error("Nav update error:", err);
    }
});
