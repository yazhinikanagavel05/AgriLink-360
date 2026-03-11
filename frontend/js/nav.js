document.addEventListener('DOMContentLoaded', async () => {
    const navLinks = document.querySelector('.nav-links');
    if (!navLinks) return;

    try {
        const response = await fetch('/api/auth/current_user');
        const user = await response.json();

        // Remove old login button if exists
        const oldLoginBtns = document.querySelectorAll('nav .btn-secondary, nav .btn-primary');
        oldLoginBtns.forEach(btn => btn.remove());
        
        // Remove existing dynamic Dashboard/My Orders if they exist
        const oldDynamicLinks = document.querySelectorAll('.dynamic-nav-item');
        oldDynamicLinks.forEach(link => link.remove());

        if (user.logged_in) {
            if (user.role === 'customer') {
                const ordersItem = document.createElement('li');
                ordersItem.className = 'dynamic-nav-item';
                ordersItem.innerHTML = `<a href="customer_dashboard.html" style="color: var(--primary); font-weight: 600;">📦 My Dashboard</a>`;
                navLinks.appendChild(ordersItem);
                
                const logoutBtn = document.createElement('a');
                logoutBtn.href = '/api/customer/customer_logout';
                logoutBtn.className = 'btn btn-secondary dynamic-nav-item';
                logoutBtn.style.padding = '8px 15px';
                logoutBtn.style.marginLeft = '20px';
                logoutBtn.innerText = 'Logout';
                document.querySelector('nav').appendChild(logoutBtn);
            } else {
                // Farmer role
                const dashboardItem = document.createElement('li');
                dashboardItem.className = 'dynamic-nav-item';
                dashboardItem.innerHTML = `<a href="farmer_dashboard.html" style="color: var(--primary); font-weight: 600;">📊 Manage Farm</a>`;
                navLinks.appendChild(dashboardItem);

                const logoutBtn = document.createElement('a');
                logoutBtn.href = '/api/auth/logout';
                logoutBtn.className = 'btn btn-secondary dynamic-nav-item';
                logoutBtn.style.padding = '8px 15px';
                logoutBtn.style.marginLeft = '20px';
                logoutBtn.innerText = 'Logout';
                document.querySelector('nav').appendChild(logoutBtn);
            }
        } else {
            // Logged out - Show separate login buttons
            const farmerLogin = document.createElement('a');
            farmerLogin.href = 'login.html';
            farmerLogin.className = 'btn btn-secondary dynamic-nav-item';
            farmerLogin.style.padding = '8px 15px';
            farmerLogin.style.marginLeft = '20px';
            farmerLogin.innerText = 'Farmer Login';
            
            const customerLogin = document.createElement('a');
            customerLogin.href = 'customer_login.html';
            customerLogin.className = 'btn btn-primary dynamic-nav-item';
            customerLogin.style.padding = '8px 15px';
            customerLogin.style.marginLeft = '10px';
            customerLogin.innerText = 'Customer Login';
            
            const nav = document.querySelector('nav');
            nav.appendChild(farmerLogin);
            nav.appendChild(customerLogin);
        }
    } catch (err) {
        console.error("Nav update error:", err);
    }
});
