"""
In-memory database with seed data for the Restaurant Management System.
Firebase-ready structure - swap to Firestore later.
"""
from datetime import datetime, timedelta
import uuid
import random

# --- Settings ---
SETTINGS = {
    "gst_rate": 5.0,
    "restaurant_name": "The Grand Kitchen",
    "restaurant_address": "123 Food Street, Culinary City",
    "restaurant_phone": "+91 98765 43210",
    "currency": "₹"
}

# --- Users ---
USERS = {
    "admin-001": {
        "id": "admin-001",
        "name": "Rajesh Kumar",
        "email": "admin@restaurant.com",
        "password": "admin123",
        "role": "admin",
        "created_at": "2025-01-01T00:00:00",
        "is_active": True
    },
    "chef-001": {
        "id": "chef-001",
        "name": "Vikram Singh",
        "email": "chef@restaurant.com",
        "password": "chef123",
        "role": "chef",
        "created_at": "2025-01-15T00:00:00",
        "is_active": True
    },
    "chef-002": {
        "id": "chef-002",
        "name": "Anita Sharma",
        "email": "chef2@restaurant.com",
        "password": "chef123",
        "role": "chef",
        "created_at": "2025-02-01T00:00:00",
        "is_active": True
    },
    "waiter-001": {
        "id": "waiter-001",
        "name": "Suresh Patel",
        "email": "waiter@restaurant.com",
        "password": "waiter123",
        "role": "waiter",
        "created_at": "2025-01-20T00:00:00",
        "is_active": True
    },
    "waiter-002": {
        "id": "waiter-002",
        "name": "Priya Nair",
        "email": "waiter2@restaurant.com",
        "password": "waiter123",
        "role": "waiter",
        "created_at": "2025-02-10T00:00:00",
        "is_active": True
    }
}

# --- Menu Items ---
MENU_ITEMS = {
    "item-001": {
        "id": "item-001", "name": "Butter Chicken", "description": "Creamy tomato-based curry with tender chicken pieces",
        "price": 350, "category": "non-veg", "image_url": "🍗", "is_available": True, "times_ordered": 156
    },
    "item-002": {
        "id": "item-002", "name": "Paneer Tikka", "description": "Grilled cottage cheese marinated in spices",
        "price": 280, "category": "veg", "image_url": "🧀", "is_available": True, "times_ordered": 132
    },
    "item-003": {
        "id": "item-003", "name": "Chicken Biryani", "description": "Fragrant basmati rice with spiced chicken",
        "price": 320, "category": "non-veg", "image_url": "🍚", "is_available": True, "times_ordered": 198
    },
    "item-004": {
        "id": "item-004", "name": "Dal Makhani", "description": "Slow-cooked black lentils in creamy sauce",
        "price": 220, "category": "veg", "image_url": "🍲", "is_available": True, "times_ordered": 145
    },
    "item-005": {
        "id": "item-005", "name": "Masala Dosa", "description": "Crispy crepe filled with spiced potatoes",
        "price": 150, "category": "veg", "image_url": "🥞", "is_available": True, "times_ordered": 167
    },
    "item-006": {
        "id": "item-006", "name": "Tandoori Chicken", "description": "Clay oven roasted chicken with spices",
        "price": 380, "category": "non-veg", "image_url": "🍖", "is_available": True, "times_ordered": 89
    },
    "item-007": {
        "id": "item-007", "name": "Mango Lassi", "description": "Sweet yogurt drink with fresh mango",
        "price": 120, "category": "drinks", "image_url": "🥤", "is_available": True, "times_ordered": 210
    },
    "item-008": {
        "id": "item-008", "name": "Fresh Lime Soda", "description": "Refreshing lime with soda water",
        "price": 80, "category": "drinks", "image_url": "🍋", "is_available": True, "times_ordered": 175
    },
    "item-009": {
        "id": "item-009", "name": "Gulab Jamun", "description": "Deep-fried milk dumplings in sugar syrup",
        "price": 100, "category": "desserts", "image_url": "🍩", "is_available": True, "times_ordered": 120
    },
    "item-010": {
        "id": "item-010", "name": "Veg Spring Rolls", "description": "Crispy rolls stuffed with mixed vegetables",
        "price": 180, "category": "starters", "image_url": "🥟", "is_available": True, "times_ordered": 95
    },
    "item-011": {
        "id": "item-011", "name": "Chicken Tikka", "description": "Spiced and grilled chicken pieces",
        "price": 260, "category": "starters", "image_url": "🍢", "is_available": True, "times_ordered": 110
    },
    "item-012": {
        "id": "item-012", "name": "Naan Bread", "description": "Traditional clay oven flatbread",
        "price": 60, "category": "veg", "image_url": "🫓", "is_available": True, "times_ordered": 250
    },
    "item-013": {
        "id": "item-013", "name": "Palak Paneer", "description": "Cottage cheese in creamy spinach gravy",
        "price": 260, "category": "veg", "image_url": "🥬", "is_available": True, "times_ordered": 98
    },
    "item-014": {
        "id": "item-014", "name": "Cold Coffee", "description": "Chilled blended coffee with cream",
        "price": 150, "category": "drinks", "image_url": "☕", "is_available": True, "times_ordered": 140
    },
    "item-015": {
        "id": "item-015", "name": "Rasmalai", "description": "Soft cheese patties in sweet saffron milk",
        "price": 130, "category": "desserts", "image_url": "🍮", "is_available": True, "times_ordered": 85
    },
    "item-016": {
        "id": "item-016", "name": "Fish Curry", "description": "Fresh fish in tangy coconut curry",
        "price": 340, "category": "non-veg", "image_url": "🐟", "is_available": True, "times_ordered": 72
    },
    "item-017": {
        "id": "item-017", "name": "Chole Bhature", "description": "Spiced chickpeas with fried bread",
        "price": 200, "category": "veg", "image_url": "🫘", "is_available": True, "times_ordered": 115
    },
    "item-018": {
        "id": "item-018", "name": "Mutton Rogan Josh", "description": "Aromatic slow-cooked mutton curry",
        "price": 420, "category": "non-veg", "image_url": "🍖", "is_available": True, "times_ordered": 65
    },
}

# --- Tables ---
TABLES = {}
for i in range(1, 13):
    tid = f"table-{i:03d}"
    TABLES[tid] = {
        "id": tid,
        "number": i,
        "capacity": random.choice([2, 4, 4, 6, 6, 8]),
        "status": "available",
        "current_order_id": None
    }

# --- Orders (with historical data for analytics) ---
ORDERS = {}

def _generate_historical_orders():
    """Generate realistic historical order data for analytics."""
    now = datetime.now()
    order_statuses = ["completed"]
    waiters = ["waiter-001", "waiter-002"]
    waiter_names = {"waiter-001": "Suresh Patel", "waiter-002": "Priya Nair"}
    menu_ids = list(MENU_ITEMS.keys())

    for day_offset in range(30):
        date = now - timedelta(days=day_offset)
        num_orders = random.randint(8, 20)

        for _ in range(num_orders):
            oid = str(uuid.uuid4())[:8]
            waiter = random.choice(waiters)
            table_num = random.randint(1, 12)
            num_items = random.randint(1, 5)
            selected_items = random.sample(menu_ids, min(num_items, len(menu_ids)))

            items = []
            subtotal = 0
            for mid in selected_items:
                qty = random.randint(1, 3)
                price = MENU_ITEMS[mid]["price"]
                item_total = price * qty
                subtotal += item_total
                items.append({
                    "menu_item_id": mid,
                    "menu_item_name": MENU_ITEMS[mid]["name"],
                    "quantity": qty,
                    "price": price,
                    "total": item_total,
                    "notes": ""
                })

            gst_amount = round(subtotal * SETTINGS["gst_rate"] / 100, 2)
            discount = round(random.choice([0, 0, 0, subtotal * 0.1, 50, 100]), 2)
            total = round(subtotal + gst_amount - discount, 2)

            hour = random.randint(11, 22)
            minute = random.randint(0, 59)
            order_time = date.replace(hour=hour, minute=minute, second=0)

            ORDERS[oid] = {
                "id": oid,
                "table_id": f"table-{table_num:03d}",
                "table_number": table_num,
                "items": items,
                "status": "completed",
                "waiter_id": waiter,
                "waiter_name": waiter_names[waiter],
                "subtotal": subtotal,
                "gst_amount": gst_amount,
                "discount_amount": discount,
                "total": total,
                "payment_method": random.choice(["cash", "upi", "card"]),
                "created_at": order_time.isoformat(),
                "updated_at": order_time.isoformat()
            }

_generate_historical_orders()

# Add a few active orders
active_orders = [
    {
        "id": "active-001",
        "table_id": "table-003",
        "table_number": 3,
        "items": [
            {"menu_item_id": "item-001", "menu_item_name": "Butter Chicken", "quantity": 2, "price": 350, "total": 700, "notes": "Less spicy"},
            {"menu_item_id": "item-012", "menu_item_name": "Naan Bread", "quantity": 4, "price": 60, "total": 240, "notes": ""},
            {"menu_item_id": "item-007", "menu_item_name": "Mango Lassi", "quantity": 2, "price": 120, "total": 240, "notes": ""}
        ],
        "status": "preparing",
        "waiter_id": "waiter-001",
        "waiter_name": "Suresh Patel",
        "subtotal": 1180,
        "gst_amount": 59.0,
        "discount_amount": 0,
        "total": 1239.0,
        "payment_method": None,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    },
    {
        "id": "active-002",
        "table_id": "table-007",
        "table_number": 7,
        "items": [
            {"menu_item_id": "item-003", "menu_item_name": "Chicken Biryani", "quantity": 1, "price": 320, "total": 320, "notes": ""},
            {"menu_item_id": "item-008", "menu_item_name": "Fresh Lime Soda", "quantity": 1, "price": 80, "total": 80, "notes": "Sweet"},
            {"menu_item_id": "item-009", "menu_item_name": "Gulab Jamun", "quantity": 2, "price": 100, "total": 200, "notes": ""}
        ],
        "status": "pending",
        "waiter_id": "waiter-002",
        "waiter_name": "Priya Nair",
        "subtotal": 600,
        "gst_amount": 30.0,
        "discount_amount": 0,
        "total": 630.0,
        "payment_method": None,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
]

for order in active_orders:
    ORDERS[order["id"]] = order
    TABLES[order["table_id"]]["status"] = "occupied"
    TABLES[order["table_id"]]["current_order_id"] = order["id"]
