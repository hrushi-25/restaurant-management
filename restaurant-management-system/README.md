# 🍽️ The Grand Kitchen - Restaurant Management System

A commercial-grade restaurant management system with Web Admin Dashboard and Flutter Mobile App.

## 🚀 Quick Start

### Backend Server
```bash
cd backend
pip install -r requirements.txt
python main.py
```
Server runs at: **http://localhost:8000**

### Web Dashboard
Open **http://localhost:8000** in your browser. The backend serves the frontend automatically.

### Default Credentials
| Role | Email | Password |
|------|-------|----------|
| 👑 Admin | admin@restaurant.com | admin123 |
| 👨‍🍳 Chef | chef@restaurant.com | chef123 |
| 🧑‍💼 Waiter | waiter@restaurant.com | waiter123 |

## 📁 Project Structure
```
├── backend/          # FastAPI API server
│   ├── main.py       # Entry point + all API routes
│   ├── models.py     # Pydantic data models
│   ├── database.py   # In-memory DB with seed data
│   ├── auth.py       # JWT auth + role-based access
│   └── billing.py    # GST, discounts, PDF bills
├── frontend/         # Web Admin Dashboard
│   ├── index.html    # Login page
│   ├── register.html # Staff registration
│   ├── dashboard.html # Main dashboard
│   ├── css/styles.css # Design system
│   └── js/app.js     # Dashboard logic
└── mobile/           # Flutter mobile app
    └── lib/
        ├── main.dart
        ├── screens/  # Login, Tables, Menu, Billing, Orders
        └── services/ # API integration
```

## ✨ Features
- **Admin Dashboard** - Revenue charts, order analytics, staff performance
- **Menu Management** - Add/Edit/Delete items with categories
- **Table Management** - Real-time table status with checkout & print
- **Smart Billing** - Auto GST, discounts (fixed/%), split bill, payment methods
- **Print Bill** - Print bill per table from admin dashboard
- **Staff Registration** - Admin registers new waiters/chefs
- **Real-time Orders** - Live order feed with status updates
- **Role-Based Access** - Admin > Waiter > Chef with strict permissions

## 📱 Mobile App (Flutter)
```bash
cd mobile
flutter pub get
flutter run
```
