/**
 * Restaurant Management System - Main Dashboard Application
 * Handles all dashboard interactions, charts, orders, tables, menu, staff, billing.
 */

// ==================== GLOBALS ====================
const API = '';
let currentUser = null;
let currentToken = null;
let menuItems = [];
let orderCart = {};
let currentCheckoutOrder = null;
let selectedPaymentMethod = 'cash';
let charts = {};

// ==================== INIT ====================
document.addEventListener('DOMContentLoaded', () => {
    currentToken = localStorage.getItem('token');
    currentUser = JSON.parse(localStorage.getItem('user') || 'null');

    if (!currentToken || !currentUser) {
        window.location.href = '/';
        return;
    }

    setupUI();
    setupNavigation();
    setupEventListeners();
    loadDashboardData();

    // Auto-refresh every 30 seconds
    setInterval(refreshActiveData, 30000);
});

// ==================== API HELPER ====================
async function api(endpoint, options = {}) {
    const config = {
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${currentToken}`,
            ...options.headers
        },
        ...options
    };
    try {
        const res = await fetch(`${API}${endpoint}`, config);
        if (res.status === 401) {
            localStorage.clear();
            window.location.href = '/';
            return null;
        }
        if (res.status === 403) {
            showToast('Access denied for this action', 'error');
            return null;
        }
        const data = await res.json();
        if (!res.ok) {
            showToast(data.detail || 'An error occurred', 'error');
            return null;
        }
        return data;
    } catch (err) {
        showToast('Network error. Check server connection.', 'error');
        return null;
    }
}

// ==================== UI SETUP ====================
function setupUI() {
    document.getElementById('user-name').textContent = currentUser.name;
    document.getElementById('user-role').textContent = currentUser.role;
    document.getElementById('user-avatar').textContent = currentUser.name.charAt(0).toUpperCase();

    const now = new Date();
    document.getElementById('topbar-date').textContent = now.toLocaleDateString('en-IN', {
        weekday: 'short', year: 'numeric', month: 'short', day: 'numeric'
    });

    document.getElementById('page-subtitle').textContent =
        `Welcome back, ${currentUser.name}!`;

    // Role-based visibility
    if (currentUser.role !== 'admin') {
        document.querySelectorAll('.admin-only').forEach(el => el.style.display = 'none');
    }

    // Chef: only show orders section
    if (currentUser.role === 'chef') {
        document.querySelector('[data-section="tables"]').style.display = 'none';
        // Auto navigate to orders
        navigateToSection('orders');
    }
}

// ==================== NAVIGATION ====================
function setupNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            const section = item.dataset.section;
            navigateToSection(section);
        });
    });

    // Mobile menu toggle
    document.getElementById('menu-toggle').addEventListener('click', () => {
        document.getElementById('sidebar').classList.toggle('open');
        document.getElementById('sidebar-overlay').classList.toggle('show');
    });

    document.getElementById('sidebar-overlay').addEventListener('click', () => {
        document.getElementById('sidebar').classList.remove('open');
        document.getElementById('sidebar-overlay').classList.remove('show');
    });

    // Logout
    document.getElementById('logout-btn').addEventListener('click', () => {
        localStorage.clear();
        window.location.href = '/';
    });
}

function navigateToSection(section) {
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));

    const navItem = document.querySelector(`.nav-item[data-section="${section}"]`);
    const sectionEl = document.getElementById(`section-${section}`);

    if (navItem) navItem.classList.add('active');
    if (sectionEl) sectionEl.classList.add('active');

    const titles = {
        overview: 'Dashboard',
        orders: 'Orders',
        tables: 'Tables',
        menu: 'Menu Management',
        staff: 'Staff Management',
        settings: 'Settings'
    };
    document.getElementById('page-title').textContent = titles[section] || 'Dashboard';

    // Close mobile sidebar
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('sidebar-overlay').classList.remove('show');

    // Load section data
    if (section === 'orders') loadOrders();
    if (section === 'tables') loadTables();
    if (section === 'menu') loadMenu();
    if (section === 'staff') loadStaff();
    if (section === 'settings') loadSettings();
}

// ==================== EVENT LISTENERS ====================
function setupEventListeners() {
    // Order status filter tabs
    document.querySelectorAll('#order-status-filter .tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('#order-status-filter .tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            loadOrders(btn.dataset.filter);
        });
    });

    // Table filter tabs
    document.querySelectorAll('.table-filter').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.table-filter').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            loadTables(btn.dataset.filter);
        });
    });

    // Menu category tabs
    document.querySelectorAll('#menu-category-tabs .filter-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('#menu-category-tabs .filter-tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            loadMenu(tab.dataset.category);
        });
    });

    // Add menu item
    document.getElementById('add-menu-btn')?.addEventListener('click', () => openMenuItemModal());
    document.getElementById('save-menu-item-btn').addEventListener('click', saveMenuItem);

    // Order menu tabs
    document.querySelectorAll('#order-menu-tabs .filter-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('#order-menu-tabs .filter-tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            renderOrderMenuItems(tab.dataset.cat);
        });
    });

    // Place order
    document.getElementById('place-order-btn').addEventListener('click', placeOrder);

    // Checkout
    document.getElementById('complete-checkout-btn').addEventListener('click', completeCheckout);
    document.getElementById('print-bill-btn').addEventListener('click', printBill);

    // Payment method selection
    document.querySelectorAll('.payment-option').forEach(opt => {
        opt.addEventListener('click', () => {
            document.querySelectorAll('.payment-option').forEach(o => o.classList.remove('selected'));
            opt.classList.add('selected');
            selectedPaymentMethod = opt.dataset.method;
        });
    });

    // Discount type change
    document.getElementById('checkout-discount-type').addEventListener('change', (e) => {
        const group = document.getElementById('checkout-discount-value-group');
        group.style.display = e.target.value ? 'block' : 'none';
        recalcCheckout();
    });

    document.getElementById('checkout-discount-value').addEventListener('input', recalcCheckout);

    // Split bill change
    document.getElementById('checkout-split').addEventListener('change', (e) => {
        const count = parseInt(e.target.value);
        const splitInfo = document.getElementById('split-info');
        if (count > 1) {
            splitInfo.style.display = 'block';
            recalcCheckout();
        } else {
            splitInfo.style.display = 'none';
        }
    });

    // Settings save
    document.getElementById('save-restaurant-btn')?.addEventListener('click', saveRestaurantSettings);
    document.getElementById('save-tax-btn')?.addEventListener('click', saveTaxSettings);
}

// ==================== DASHBOARD DATA ====================
async function loadDashboardData() {
    loadRecentOrders();

    if (currentUser.role === 'admin') {
        loadRevenueStats();
        loadCharts();
    }

    loadActiveOrdersBadge();
}

async function refreshActiveData() {
    loadActiveOrdersBadge();
    if (document.getElementById('section-orders').classList.contains('active')) {
        const activeFilter = document.querySelector('#order-status-filter .tab-btn.active');
        loadOrders(activeFilter?.dataset.filter || 'active');
    }
}

async function loadRevenueStats() {
    const revenue = await api('/api/analytics/revenue');
    if (!revenue) return;

    document.getElementById('stat-daily-rev').textContent = '₹' + formatNumber(revenue.daily);
    document.getElementById('stat-total-orders').textContent = formatNumber(revenue.order_count);
    document.getElementById('stat-monthly-rev').textContent = '₹' + formatNumber(revenue.monthly);
    document.getElementById('stat-avg-order').textContent = '₹' + formatNumber(revenue.avg_order_value);
}

async function loadActiveOrdersBadge() {
    const orders = await api('/api/orders/active');
    if (!orders) return;

    const badge = document.getElementById('active-orders-badge');
    if (orders.length > 0) {
        badge.style.display = 'inline';
        badge.textContent = orders.length;
    } else {
        badge.style.display = 'none';
    }
}

async function loadRecentOrders() {
    const orders = await api('/api/orders?limit=10');
    if (!orders) return;

    const tbody = document.getElementById('recent-orders-body');
    tbody.innerHTML = orders.map(o => `
        <tr>
            <td><strong>#${o.id}</strong></td>
            <td>Table ${o.table_number}</td>
            <td>${o.items.length} items</td>
            <td><strong>₹${formatNumber(o.total)}</strong></td>
            <td><span class="status-badge status-${o.status}">${o.status}</span></td>
            <td>${o.waiter_name}</td>
            <td>${formatTime(o.created_at)}</td>
        </tr>
    `).join('');
}

// ==================== CHARTS ====================
async function loadCharts() {
    const [dailyRev, topItems, catSales, orderStats] = await Promise.all([
        api('/api/analytics/daily-revenue?days=30'),
        api('/api/analytics/top-items?limit=8'),
        api('/api/analytics/category-sales'),
        api('/api/analytics/order-stats')
    ]);

    if (dailyRev) renderRevenueChart(dailyRev);
    if (topItems) renderTopItemsChart(topItems);
    if (catSales) renderCategoryChart(catSales);
    if (orderStats) renderPaymentChart(orderStats);
}

function renderRevenueChart(data) {
    const ctx = document.getElementById('revenueChart');
    if (charts.revenue) charts.revenue.destroy();

    charts.revenue = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map(d => d.label),
            datasets: [{
                label: 'Revenue (₹)',
                data: data.map(d => d.revenue),
                borderColor: '#6C5CE7',
                backgroundColor: 'rgba(108, 92, 231, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#6C5CE7',
                pointBorderColor: '#6C5CE7',
                pointRadius: 3,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1A1A2E',
                    titleColor: '#EAEAEA',
                    bodyColor: '#A0A0B8',
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1,
                    padding: 12,
                    callbacks: {
                        label: ctx => `₹${formatNumber(ctx.parsed.y)}`
                    }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#6C6C80', font: { size: 10 }, maxTicksLimit: 10 }
                },
                y: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: {
                        color: '#6C6C80',
                        font: { size: 10 },
                        callback: v => '₹' + formatNumber(v)
                    }
                }
            }
        }
    });
}

function renderTopItemsChart(items) {
    const ctx = document.getElementById('topItemsChart');
    if (charts.topItems) charts.topItems.destroy();

    const colors = ['#6C5CE7', '#FD7272', '#00B894', '#0984E3', '#FDCB6E', '#E84393', '#00CEC9', '#A29BFE'];

    charts.topItems = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: items.map(i => i.name.length > 15 ? i.name.substring(0, 15) + '...' : i.name),
            datasets: [{
                label: 'Orders',
                data: items.map(i => i.times_ordered),
                backgroundColor: colors,
                borderRadius: 6,
                borderSkipped: false
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#6C6C80', font: { size: 10 } }
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#A0A0B8', font: { size: 11 } }
                }
            }
        }
    });
}

function renderCategoryChart(data) {
    const ctx = document.getElementById('categoryChart');
    if (charts.category) charts.category.destroy();

    const colorMap = {
        'veg': '#00B894', 'non-veg': '#FD7272', 'drinks': '#0984E3',
        'desserts': '#E84393', 'starters': '#FDCB6E'
    };

    charts.category = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.map(c => c.category.toUpperCase()),
            datasets: [{
                data: data.map(c => c.total_orders),
                backgroundColor: data.map(c => colorMap[c.category] || '#6C5CE7'),
                borderWidth: 0,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#A0A0B8', padding: 16, font: { size: 11 } }
                }
            }
        }
    });
}

function renderPaymentChart(stats) {
    const ctx = document.getElementById('paymentChart');
    if (charts.payment) charts.payment.destroy();

    const breakdown = stats.payment_breakdown || {};
    const labels = Object.keys(breakdown).map(k => k.toUpperCase());
    const values = Object.values(breakdown).map(v => v.count);
    const colors = { CASH: '#00B894', UPI: '#0984E3', CARD: '#FDCB6E' };

    charts.payment = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: labels.map(l => colors[l] || '#6C5CE7'),
                borderWidth: 0,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#A0A0B8', padding: 16, font: { size: 11 } }
                }
            }
        }
    });
}

// ==================== ORDERS ====================
async function loadOrders(filter = 'active') {
    let orders;
    if (filter === 'active') {
        orders = await api('/api/orders/active');
    } else if (filter === 'completed') {
        orders = await api('/api/orders?status=completed&limit=50');
    } else {
        orders = await api('/api/orders?limit=50');
    }

    if (!orders) return;

    const container = document.getElementById('orders-list');
    if (orders.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">📋</div>
                <h3>No orders found</h3>
                <p>Orders will appear here in real-time</p>
            </div>`;
        return;
    }

    container.innerHTML = orders.map(o => `
        <div class="order-feed-item">
            <div class="order-feed-header">
                <div>
                    <span class="order-feed-id">#${o.id}</span>
                    <span style="margin-left:8px;">Table ${o.table_number}</span>
                </div>
                <div style="display:flex;align-items:center;gap:8px;">
                    <span class="status-badge status-${o.status}">${o.status}</span>
                    <span class="order-feed-time">${formatTime(o.created_at)}</span>
                </div>
            </div>
            <div class="order-feed-details">
                ${o.items.map(i => `${i.menu_item_name} x${i.quantity}`).join(' • ')}
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-top:12px;">
                <strong style="font-size:16px;">₹${formatNumber(o.total)}</strong>
                <div style="display:flex;gap:6px;">
                    ${o.status === 'pending' ? `<button class="btn btn-sm btn-primary" onclick="updateOrderStatus('${o.id}', 'preparing')">🍳 Start Preparing</button>` : ''}
                    ${o.status === 'preparing' ? `<button class="btn btn-sm btn-success" onclick="updateOrderStatus('${o.id}', 'ready')">✅ Mark Ready</button>` : ''}
                    ${o.status === 'ready' ? `<button class="btn btn-sm btn-primary" onclick="updateOrderStatus('${o.id}', 'served')">🍽️ Mark Served</button>` : ''}
                    ${(o.status === 'served' || o.status === 'ready') && (currentUser.role === 'admin' || currentUser.role === 'waiter') ? `<button class="btn btn-sm btn-success" onclick="openCheckout('${o.id}')">💳 Checkout</button>` : ''}
                </div>
            </div>
        </div>
    `).join('');
}

async function updateOrderStatus(orderId, status) {
    const data = await api(`/api/orders/${orderId}/status`, {
        method: 'PUT',
        body: JSON.stringify({ status })
    });

    if (data) {
        showToast(`Order #${orderId} → ${status}`, 'success');
        loadOrders(document.querySelector('#order-status-filter .tab-btn.active')?.dataset.filter || 'active');
        loadActiveOrdersBadge();
        if (document.getElementById('section-tables').classList.contains('active')) loadTables();
    }
}

// ==================== TABLES ====================
async function loadTables(filter = 'all') {
    const tables = await api('/api/tables');
    if (!tables) return;

    let filtered = tables;
    if (filter !== 'all') {
        filtered = tables.filter(t => t.status === filter);
    }

    const grid = document.getElementById('tables-grid');
    grid.innerHTML = filtered.map(t => {
        const isOccupied = t.status === 'occupied';
        return `
        <div class="table-card ${t.status}">
            <div class="table-card-header">
                <div>
                    <div class="table-number">🪑 Table ${t.number}</div>
                    <div class="table-capacity">👥 ${t.capacity} seats</div>
                </div>
                <span class="status-badge status-${isOccupied ? 'preparing' : 'completed'}">${t.status}</span>
            </div>
            ${isOccupied && t.current_order_id ? `
                <div id="table-order-${t.id}" class="table-order-info">
                    <div style="text-align:center;padding:8px;"><div class="spinner" style="margin:0 auto;width:24px;height:24px;"></div></div>
                </div>
            ` : `
                <div style="text-align:center;padding:20px;color:var(--text-muted);">
                    <div style="font-size:32px;margin-bottom:8px;">✨</div>
                    <p>Table is available</p>
                </div>
            `}
            <div class="table-actions">
                ${!isOccupied && (currentUser.role === 'admin' || currentUser.role === 'waiter') ? `
                    <button class="btn btn-primary btn-sm" onclick="openNewOrder('${t.id}')">📝 New Order</button>
                ` : ''}
                ${isOccupied && t.current_order_id && (currentUser.role === 'admin' || currentUser.role === 'waiter') ? `
                    <button class="btn btn-success btn-sm" onclick="openCheckout('${t.current_order_id}')">💳 Checkout</button>
                ` : ''}
                ${isOccupied && t.current_order_id && currentUser.role === 'admin' ? `
                    <button class="btn btn-ghost btn-sm" onclick="printTableBill('${t.current_order_id}')">🖨️ Print Bill</button>
                ` : ''}
            </div>
        </div>`;
    }).join('');

    // Load order details for occupied tables
    for (const t of filtered) {
        if (t.status === 'occupied' && t.current_order_id) {
            loadTableOrderDetails(t.id, t.current_order_id);
        }
    }
}

async function loadTableOrderDetails(tableId, orderId) {
    const order = await api(`/api/orders/${orderId}`);
    if (!order) return;

    const container = document.getElementById(`table-order-${tableId}`);
    if (!container) return;

    container.innerHTML = `
        ${order.items.map(i => `
            <div class="order-item">
                <span>${i.menu_item_name} x${i.quantity}</span>
                <span>₹${formatNumber(i.total)}</span>
            </div>
        `).join('')}
        <div class="order-total">
            <span>Total</span>
            <span>₹${formatNumber(order.total)}</span>
        </div>
        <div style="margin-top:8px;">
            <span class="status-badge status-${order.status}">${order.status}</span>
        </div>
    `;
}

// ==================== NEW ORDER ====================
async function openNewOrder(tableId) {
    orderCart = {};

    // Load menu items
    menuItems = await api('/api/menu') || [];

    // Load available tables for dropdown
    const tables = await api('/api/tables') || [];
    const tableSelect = document.getElementById('order-table-select');
    tableSelect.innerHTML = tables.map(t =>
        `<option value="${t.id}" ${t.id === tableId ? 'selected' : ''} ${t.status === 'occupied' ? 'disabled' : ''}>
            Table ${t.number} (${t.capacity} seats) ${t.status === 'occupied' ? '- Occupied' : ''}
        </option>`
    ).join('');

    renderOrderMenuItems('all');
    updateOrderBill();

    openModal('new-order-modal');
}

function renderOrderMenuItems(category) {
    const filtered = category === 'all' ? menuItems : menuItems.filter(i => i.category === category);
    const container = document.getElementById('order-menu-list');

    container.innerHTML = filtered.map(item => {
        const inCart = orderCart[item.id];
        return `
        <div style="display:flex;align-items:center;justify-content:space-between;padding:10px;border-bottom:1px solid var(--border-color);transition:background 0.15s;" 
             onmouseover="this.style.background='var(--bg-glass)'" onmouseout="this.style.background='transparent'">
            <div style="display:flex;align-items:center;gap:12px;">
                <span style="font-size:24px;">${item.image_url}</span>
                <div>
                    <div style="font-weight:600;font-size:14px;">${item.name}</div>
                    <div style="font-size:12px;color:var(--text-muted);">₹${item.price}</div>
                </div>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
                ${inCart ? `
                    <button class="btn btn-ghost btn-sm" onclick="removeFromCart('${item.id}')" style="width:28px;height:28px;padding:0;">−</button>
                    <span style="font-weight:600;min-width:20px;text-align:center;">${inCart.quantity}</span>
                ` : ''}
                <button class="btn btn-primary btn-sm" onclick="addToCart('${item.id}')" style="width:28px;height:28px;padding:0;">+</button>
            </div>
        </div>`;
    }).join('');
}

function addToCart(itemId) {
    const item = menuItems.find(i => i.id === itemId);
    if (!item) return;

    if (orderCart[itemId]) {
        orderCart[itemId].quantity++;
    } else {
        orderCart[itemId] = { ...item, quantity: 1 };
    }

    const activeTab = document.querySelector('#order-menu-tabs .filter-tab.active');
    renderOrderMenuItems(activeTab?.dataset.cat || 'all');
    updateOrderBill();
}

function removeFromCart(itemId) {
    if (orderCart[itemId]) {
        orderCart[itemId].quantity--;
        if (orderCart[itemId].quantity <= 0) delete orderCart[itemId];
    }

    const activeTab = document.querySelector('#order-menu-tabs .filter-tab.active');
    renderOrderMenuItems(activeTab?.dataset.cat || 'all');
    updateOrderBill();
}

function updateOrderBill() {
    const items = Object.values(orderCart);
    const panel = document.getElementById('order-bill-panel');

    if (items.length === 0) {
        panel.style.display = 'none';
        return;
    }

    panel.style.display = 'block';
    const billItems = document.getElementById('order-bill-items');
    billItems.innerHTML = items.map(i => `
        <div class="billing-item">
            <span class="billing-item-name">${i.image_url} ${i.name}</span>
            <span style="color:var(--text-muted);">x${i.quantity}</span>
            <span class="billing-item-price">₹${formatNumber(i.price * i.quantity)}</span>
        </div>
    `).join('');

    const subtotal = items.reduce((s, i) => s + i.price * i.quantity, 0);
    const gst = Math.round(subtotal * 5) / 100;
    const total = subtotal + gst;

    document.getElementById('order-subtotal').textContent = '₹' + formatNumber(subtotal);
    document.getElementById('order-gst').textContent = '₹' + formatNumber(gst);
    document.getElementById('order-total').textContent = '₹' + formatNumber(total);
}

async function placeOrder() {
    const items = Object.values(orderCart);
    if (items.length === 0) {
        showToast('Please add items to the order', 'error');
        return;
    }

    const tableId = document.getElementById('order-table-select').value;
    const btn = document.getElementById('place-order-btn');
    btn.disabled = true;
    btn.textContent = 'Placing Order...';

    const order = await api('/api/orders', {
        method: 'POST',
        body: JSON.stringify({
            table_id: tableId,
            items: items.map(i => ({
                menu_item_id: i.id,
                quantity: i.quantity,
                notes: ''
            })),
            waiter_id: currentUser.id
        })
    });

    if (order) {
        showToast(`Order #${order.id} placed for Table ${order.table_number}!`, 'success');
        closeModal('new-order-modal');
        orderCart = {};
        loadTables();
        loadActiveOrdersBadge();
    }

    btn.disabled = false;
    btn.textContent = '✅ Place Order';
}

// ==================== CHECKOUT ====================
async function openCheckout(orderId) {
    const order = await api(`/api/orders/${orderId}`);
    if (!order) return;

    currentCheckoutOrder = order;
    selectedPaymentMethod = 'cash';

    // Reset UI
    document.getElementById('checkout-discount-type').value = '';
    document.getElementById('checkout-discount-value').value = '0';
    document.getElementById('checkout-discount-value-group').style.display = 'none';
    document.getElementById('checkout-split').value = '1';
    document.getElementById('split-info').style.display = 'none';

    document.querySelectorAll('.payment-option').forEach(o => o.classList.remove('selected'));
    document.querySelector('.payment-option[data-method="cash"]').classList.add('selected');

    // Fill items
    document.getElementById('checkout-items').innerHTML = order.items.map(i => `
        <div class="billing-item">
            <span class="billing-item-name">${i.menu_item_name}</span>
            <span style="color:var(--text-muted);">x${i.quantity}</span>
            <span class="billing-item-price">₹${formatNumber(i.total)}</span>
        </div>
    `).join('');

    recalcCheckout();
    openModal('checkout-modal');
}

function recalcCheckout() {
    if (!currentCheckoutOrder) return;

    const subtotal = currentCheckoutOrder.subtotal;
    const discountType = document.getElementById('checkout-discount-type').value;
    const discountValue = parseFloat(document.getElementById('checkout-discount-value').value) || 0;

    let discount = 0;
    if (discountType === 'percentage') {
        discount = subtotal * discountValue / 100;
    } else if (discountType === 'fixed') {
        discount = Math.min(discountValue, subtotal);
    }

    const taxable = subtotal - discount;
    const gst = Math.round(taxable * 5) / 100;
    const total = taxable + gst;

    document.getElementById('checkout-subtotal').textContent = '₹' + formatNumber(subtotal);
    document.getElementById('checkout-discount').textContent = '-₹' + formatNumber(discount);
    document.getElementById('checkout-gst').textContent = '₹' + formatNumber(gst);
    document.getElementById('checkout-total').textContent = '₹' + formatNumber(total);

    // Split
    const splitCount = parseInt(document.getElementById('checkout-split').value) || 1;
    if (splitCount > 1) {
        document.getElementById('split-amount').textContent = '₹' + formatNumber(Math.ceil(total / splitCount));
    }
}

async function completeCheckout() {
    if (!currentCheckoutOrder) return;

    const btn = document.getElementById('complete-checkout-btn');
    btn.disabled = true;
    btn.textContent = 'Processing...';

    const discountType = document.getElementById('checkout-discount-type').value || null;
    const discountValue = parseFloat(document.getElementById('checkout-discount-value').value) || 0;

    const result = await api('/api/billing/checkout', {
        method: 'POST',
        body: JSON.stringify({
            order_id: currentCheckoutOrder.id,
            discount_type: discountType,
            discount_value: discountValue,
            payment_method: selectedPaymentMethod
        })
    });

    if (result) {
        showToast(`Table ${result.table_number} checked out! Total: ₹${formatNumber(result.total)}`, 'success');
        closeModal('checkout-modal');
        currentCheckoutOrder = null;
        loadTables();
        loadOrders();
        loadActiveOrdersBadge();
        if (currentUser.role === 'admin') loadRevenueStats();
    }

    btn.disabled = false;
    btn.textContent = '✅ Complete';
}

// ==================== PRINT BILL ====================
async function printTableBill(orderId) {
    const order = await api(`/api/orders/${orderId}`);
    if (!order) return;

    generateAndPrintBill(order);
}

function printBill() {
    if (!currentCheckoutOrder) return;
    generateAndPrintBill(currentCheckoutOrder);
}

function generateAndPrintBill(order) {
    const discountType = document.getElementById('checkout-discount-type')?.value;
    const discountValue = parseFloat(document.getElementById('checkout-discount-value')?.value) || 0;

    let discount = order.discount_amount || 0;
    if (discountType === 'percentage') {
        discount = order.subtotal * discountValue / 100;
    } else if (discountType === 'fixed') {
        discount = Math.min(discountValue, order.subtotal);
    }

    const taxable = order.subtotal - discount;
    const gst = Math.round(taxable * 5) / 100;
    const total = taxable + gst;

    const printArea = document.getElementById('print-bill-area');
    printArea.innerHTML = `
        <div style="max-width:300px;margin:0 auto;font-family:monospace;font-size:12px;color:#000;">
            <div style="text-align:center;margin-bottom:10px;">
                <h2 style="margin:0;font-size:18px;">The Grand Kitchen</h2>
                <p style="margin:2px 0;font-size:11px;">123 Food Street, Culinary City</p>
                <p style="margin:2px 0;font-size:11px;">Ph: +91 98765 43210</p>
            </div>
            <hr style="border-style:dashed;">
            <p><strong>Bill No:</strong> ${order.id}</p>
            <p><strong>Table:</strong> ${order.table_number}</p>
            <p><strong>Date:</strong> ${new Date(order.created_at).toLocaleString()}</p>
            <p><strong>Waiter:</strong> ${order.waiter_name}</p>
            <hr style="border-style:dashed;">
            <table style="width:100%;border-collapse:collapse;font-size:11px;">
                <thead>
                    <tr style="border-bottom:1px solid #000;">
                        <th style="text-align:left;padding:4px 0;">Item</th>
                        <th style="text-align:center;">Qty</th>
                        <th style="text-align:right;">Price</th>
                        <th style="text-align:right;">Total</th>
                    </tr>
                </thead>
                <tbody>
                    ${order.items.map(i => `
                        <tr>
                            <td style="padding:3px 0;">${i.menu_item_name}</td>
                            <td style="text-align:center;">${i.quantity}</td>
                            <td style="text-align:right;">₹${i.price}</td>
                            <td style="text-align:right;">₹${i.total}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
            <hr style="border-style:dashed;">
            <div style="display:flex;justify-content:space-between;padding:2px 0;"><span>Subtotal:</span><span>₹${formatNumber(order.subtotal)}</span></div>
            ${discount > 0 ? `<div style="display:flex;justify-content:space-between;padding:2px 0;"><span>Discount:</span><span>-₹${formatNumber(discount)}</span></div>` : ''}
            <div style="display:flex;justify-content:space-between;padding:2px 0;"><span>GST (5%):</span><span>₹${formatNumber(gst)}</span></div>
            <hr>
            <div style="display:flex;justify-content:space-between;padding:4px 0;font-size:16px;font-weight:bold;"><span>TOTAL:</span><span>₹${formatNumber(total)}</span></div>
            <hr>
            ${order.payment_method ? `<p style="text-align:center;">Payment: ${order.payment_method.toUpperCase()}</p>` : ''}
            <p style="text-align:center;margin-top:10px;">Thank you for dining with us!</p>
            <p style="text-align:center;font-size:10px;">Visit again!</p>
        </div>
    `;

    window.print();
}

// ==================== MENU MANAGEMENT ====================
async function loadMenu(category = 'all') {
    const items = await api(category !== 'all' ? `/api/menu?category=${category}` : '/api/menu');
    if (!items) return;

    const grid = document.getElementById('menu-grid');
    grid.innerHTML = items.map(item => `
        <div class="menu-item-card">
            <div class="menu-item-icon">${item.image_url}</div>
            <div class="menu-item-name">${item.name}</div>
            <div class="menu-item-desc">${item.description}</div>
            <div style="margin-bottom:8px;">
                <span class="category-badge cat-${item.category}">${item.category}</span>
                ${!item.is_available ? '<span class="status-badge status-cancelled" style="margin-left:4px;">Unavailable</span>' : ''}
            </div>
            <div class="menu-item-footer">
                <div class="menu-item-price">₹${item.price}</div>
                <div class="menu-item-actions admin-only">
                    <button class="btn btn-ghost btn-sm" onclick="openMenuItemModal('${item.id}')">✏️</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteMenuItem('${item.id}')">🗑️</button>
                </div>
            </div>
            <div style="margin-top:8px;font-size:12px;color:var(--text-muted);">Ordered ${item.times_ordered} times</div>
        </div>
    `).join('');

    // Re-apply role visibility
    if (currentUser.role !== 'admin') {
        document.querySelectorAll('.admin-only').forEach(el => el.style.display = 'none');
    }
}

function openMenuItemModal(itemId = null) {
    const modal = document.getElementById('menu-item-modal');
    const title = document.getElementById('menu-modal-title');

    if (itemId) {
        title.textContent = 'Edit Menu Item';
        api(`/api/menu/${itemId}`).then(item => {
            if (!item) return;
            document.getElementById('menu-item-id').value = item.id;
            document.getElementById('menu-item-name').value = item.name;
            document.getElementById('menu-item-desc').value = item.description;
            document.getElementById('menu-item-price').value = item.price;
            document.getElementById('menu-item-category').value = item.category;
            document.getElementById('menu-item-emoji').value = item.image_url;
        });
    } else {
        title.textContent = 'Add Menu Item';
        document.getElementById('menu-item-id').value = '';
        document.getElementById('menu-item-name').value = '';
        document.getElementById('menu-item-desc').value = '';
        document.getElementById('menu-item-price').value = '';
        document.getElementById('menu-item-category').value = 'veg';
        document.getElementById('menu-item-emoji').value = '';
    }

    openModal('menu-item-modal');
}

async function saveMenuItem() {
    const id = document.getElementById('menu-item-id').value;
    const data = {
        name: document.getElementById('menu-item-name').value,
        description: document.getElementById('menu-item-desc').value,
        price: parseFloat(document.getElementById('menu-item-price').value),
        category: document.getElementById('menu-item-category').value,
        image_url: document.getElementById('menu-item-emoji').value || '🍽️'
    };

    let result;
    if (id) {
        result = await api(`/api/menu/${id}`, { method: 'PUT', body: JSON.stringify(data) });
    } else {
        result = await api('/api/menu', { method: 'POST', body: JSON.stringify(data) });
    }

    if (result) {
        showToast(`Menu item ${id ? 'updated' : 'added'}!`, 'success');
        closeModal('menu-item-modal');
        loadMenu();
    }
}

async function deleteMenuItem(itemId) {
    if (!confirm('Delete this menu item?')) return;

    const result = await api(`/api/menu/${itemId}`, { method: 'DELETE' });
    if (result) {
        showToast('Menu item deleted', 'success');
        loadMenu();
    }
}

// ==================== STAFF ====================
async function loadStaff() {
    const [users, performance] = await Promise.all([
        api('/api/auth/users'),
        api('/api/analytics/staff-performance')
    ]);

    if (users) {
        const grid = document.getElementById('staff-grid');
        grid.innerHTML = users.map(u => `
            <div class="staff-card">
                <div class="staff-avatar ${u.role}">${u.name.charAt(0)}</div>
                <div class="staff-info">
                    <h4>${u.name}</h4>
                    <div class="staff-role">${u.role === 'admin' ? '👑 ' : u.role === 'chef' ? '👨‍🍳 ' : '🧑‍💼 '}${u.role}</div>
                    <div style="font-size:12px;color:var(--text-muted);">${u.email}</div>
                    <div style="margin-top:4px;">
                        <span class="status-badge ${u.is_active ? 'status-completed' : 'status-cancelled'}">
                            ${u.is_active ? 'Active' : 'Inactive'}
                        </span>
                    </div>
                </div>
            </div>
        `).join('');
    }

    if (performance) {
        const tbody = document.getElementById('staff-performance-body');
        tbody.innerHTML = performance.map(s => `
            <tr>
                <td><strong>${s.name}</strong></td>
                <td><span class="category-badge cat-${s.role === 'waiter' ? 'drinks' : 'non-veg'}">${s.role}</span></td>
                <td>${s.orders_handled}</td>
                <td><strong>₹${formatNumber(s.total_revenue)}</strong></td>
                <td>₹${formatNumber(s.avg_order_value)}</td>
            </tr>
        `).join('');
    }
}

// ==================== SETTINGS ====================
async function loadSettings() {
    const settings = await api('/api/settings');
    if (!settings) return;

    document.getElementById('setting-name').value = settings.restaurant_name || '';
    document.getElementById('setting-address').value = settings.restaurant_address || '';
    document.getElementById('setting-phone').value = settings.restaurant_phone || '';
    document.getElementById('setting-gst').value = settings.gst_rate || 5;
}

async function saveRestaurantSettings() {
    const result = await api('/api/settings', {
        method: 'PUT',
        body: JSON.stringify({
            restaurant_name: document.getElementById('setting-name').value,
            restaurant_address: document.getElementById('setting-address').value,
            restaurant_phone: document.getElementById('setting-phone').value
        })
    });

    if (result) showToast('Restaurant info updated!', 'success');
}

async function saveTaxSettings() {
    const result = await api('/api/settings', {
        method: 'PUT',
        body: JSON.stringify({
            gst_rate: parseFloat(document.getElementById('setting-gst').value)
        })
    });

    if (result) showToast('GST rate updated!', 'success');
}

// ==================== MODAL HELPERS ====================
function openModal(id) {
    document.getElementById(id).classList.add('show');
}

function closeModal(id) {
    document.getElementById(id).classList.remove('show');
}

// Close modals on overlay click
document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', (e) => {
        if (e.target === overlay) overlay.classList.remove('show');
    });
});

// ==================== UTILITY ====================
function formatNumber(num) {
    if (num === undefined || num === null) return '0';
    return Number(num).toLocaleString('en-IN', { maximumFractionDigits: 0 });
}

function formatTime(isoString) {
    if (!isoString) return '';
    const d = new Date(isoString);
    const now = new Date();
    const diff = now - d;

    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return Math.floor(diff / 60000) + 'm ago';
    if (diff < 86400000) return Math.floor(diff / 3600000) + 'h ago';
    return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const icons = { success: '✅', error: '❌', info: 'ℹ️' };
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span class="toast-icon">${icons[type] || 'ℹ️'}</span>
        <span class="toast-message">${message}</span>
    `;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}
