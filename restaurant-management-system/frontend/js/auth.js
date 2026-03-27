/**
 * Authentication module - Login page logic
 */
const API_BASE = '';

document.addEventListener('DOMContentLoaded', () => {
    // Check if already logged in
    const token = localStorage.getItem('token');
    if (token) {
        const user = JSON.parse(localStorage.getItem('user') || '{}');
        if (user.role === 'admin') {
            window.location.href = '/dashboard';
        } else if (user.role === 'chef') {
            window.location.href = '/dashboard';
        } else if (user.role === 'waiter') {
            window.location.href = '/dashboard';
        }
        return;
    }

    // Login form
    const form = document.getElementById('login-form');
    const alertBox = document.getElementById('alert-box');

    function showAlert(message, type) {
        alertBox.textContent = message;
        alertBox.className = `alert show alert-${type}`;
        setTimeout(() => alertBox.classList.remove('show'), 5000);
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('email').value.trim();
        const password = document.getElementById('password').value;
        const btn = document.getElementById('login-btn');

        btn.disabled = true;
        btn.textContent = 'Signing in...';

        try {
            const response = await fetch(`${API_BASE}/api/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password })
            });

            const data = await response.json();

            if (response.ok) {
                localStorage.setItem('token', data.access_token);
                localStorage.setItem('user', JSON.stringify(data.user));
                showAlert('Login successful! Redirecting...', 'success');
                setTimeout(() => {
                    window.location.href = '/dashboard';
                }, 500);
            } else {
                showAlert(data.detail || 'Login failed. Please check credentials.', 'error');
            }
        } catch (err) {
            showAlert('Network error. Please ensure the server is running.', 'error');
        }

        btn.disabled = false;
        btn.textContent = '🔐 Sign In';
    });

    // Quick login buttons
    document.querySelectorAll('.quick-login').forEach(btn => {
        btn.addEventListener('click', () => {
            document.getElementById('email').value = btn.dataset.email;
            document.getElementById('password').value = btn.dataset.password;
            form.dispatchEvent(new Event('submit'));
        });
    });
});
