"""
Restaurant Management System - FastAPI Backend
Main application with all API endpoints.
"""
from fastapi import FastAPI, Depends, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from datetime import datetime, timedelta
from typing import Optional, List
import uuid
import os
import io

from models import (
    UserCreate, UserLogin, TokenResponse, UserResponse,
    MenuItemCreate, MenuItemUpdate, MenuItemResponse,
    OrderCreate, OrderItemCreate, OrderResponse, OrderStatusUpdate, OrderStatus,
    BillRequest, SplitBillRequest, PaymentMethod,
    TableResponse, TableStatus,
    SettingsUpdate, RevenueResponse, StaffPerformance,
    UserRole, Category
)
import database as db
import auth
import billing

app = FastAPI(title="Restaurant Management System", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# ==================== AUTH ENDPOINTS ====================

@app.post("/api/auth/login")
async def login(data: UserLogin):
    return auth.login_user(data.email, data.password)


@app.post("/api/auth/register")
async def register(data: UserCreate, current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    return auth.register_user(data.name, data.email, data.password, data.role.value)


@app.get("/api/auth/me")
async def get_me(current_user: dict = Depends(auth.get_current_user)):
    return {
        "id": current_user["id"],
        "name": current_user["name"],
        "email": current_user["email"],
        "role": current_user["role"],
        "created_at": current_user["created_at"],
        "is_active": current_user["is_active"]
    }


@app.get("/api/auth/users")
async def list_users(current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    return [
        {
            "id": u["id"], "name": u["name"], "email": u["email"],
            "role": u["role"], "created_at": u["created_at"], "is_active": u["is_active"]
        }
        for u in db.USERS.values()
    ]


@app.delete("/api/auth/users/{user_id}")
async def delete_user(user_id: str, current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    if user_id not in db.USERS:
        raise HTTPException(status_code=404, detail="User not found")
    if db.USERS[user_id]["role"] == "admin":
        raise HTTPException(status_code=403, detail="Cannot delete admin user")
    db.USERS[user_id]["is_active"] = False
    return {"message": "User deactivated successfully"}


# ==================== MENU ENDPOINTS ====================

@app.get("/api/menu")
async def get_menu(category: Optional[str] = None):
    items = list(db.MENU_ITEMS.values())
    if category:
        items = [i for i in items if i["category"] == category]
    return sorted(items, key=lambda x: x["name"])


@app.get("/api/menu/{item_id}")
async def get_menu_item(item_id: str):
    if item_id not in db.MENU_ITEMS:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return db.MENU_ITEMS[item_id]


@app.post("/api/menu")
async def add_menu_item(item: MenuItemCreate, current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    item_id = f"item-{str(uuid.uuid4())[:6]}"
    new_item = {
        "id": item_id,
        "name": item.name,
        "description": item.description,
        "price": item.price,
        "category": item.category.value,
        "image_url": item.image_url or "🍽️",
        "is_available": item.is_available,
        "times_ordered": 0
    }
    db.MENU_ITEMS[item_id] = new_item
    return new_item


@app.put("/api/menu/{item_id}")
async def update_menu_item(item_id: str, item: MenuItemUpdate, current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    if item_id not in db.MENU_ITEMS:
        raise HTTPException(status_code=404, detail="Menu item not found")

    existing = db.MENU_ITEMS[item_id]
    if item.name is not None:
        existing["name"] = item.name
    if item.description is not None:
        existing["description"] = item.description
    if item.price is not None:
        existing["price"] = item.price
    if item.category is not None:
        existing["category"] = item.category.value
    if item.image_url is not None:
        existing["image_url"] = item.image_url
    if item.is_available is not None:
        existing["is_available"] = item.is_available

    return existing


@app.delete("/api/menu/{item_id}")
async def delete_menu_item(item_id: str, current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    if item_id not in db.MENU_ITEMS:
        raise HTTPException(status_code=404, detail="Menu item not found")
    del db.MENU_ITEMS[item_id]
    return {"message": "Menu item deleted"}


# ==================== TABLE ENDPOINTS ====================

@app.get("/api/tables")
async def get_tables():
    tables = list(db.TABLES.values())
    return sorted(tables, key=lambda x: x["number"])


@app.get("/api/tables/{table_id}")
async def get_table(table_id: str):
    if table_id not in db.TABLES:
        raise HTTPException(status_code=404, detail="Table not found")
    table = db.TABLES[table_id]
    result = {**table}
    if table["current_order_id"] and table["current_order_id"] in db.ORDERS:
        result["current_order"] = db.ORDERS[table["current_order_id"]]
    return result


@app.put("/api/tables/{table_id}/status")
async def update_table_status(table_id: str, status: str):
    if table_id not in db.TABLES:
        raise HTTPException(status_code=404, detail="Table not found")
    db.TABLES[table_id]["status"] = status
    return db.TABLES[table_id]


# ==================== ORDER ENDPOINTS ====================

@app.get("/api/orders")
async def get_orders(
    status: Optional[str] = None,
    table_id: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    limit: int = Query(default=50, le=500)
):
    orders = list(db.ORDERS.values())

    if status:
        orders = [o for o in orders if o["status"] == status]
    if table_id:
        orders = [o for o in orders if o["table_id"] == table_id]
    if date_from:
        orders = [o for o in orders if o["created_at"] >= date_from]
    if date_to:
        orders = [o for o in orders if o["created_at"] <= date_to]

    orders.sort(key=lambda x: x["created_at"], reverse=True)
    return orders[:limit]


@app.get("/api/orders/active")
async def get_active_orders():
    active = [o for o in db.ORDERS.values() if o["status"] in ["pending", "preparing", "ready", "served"]]
    active.sort(key=lambda x: x["created_at"], reverse=True)
    return active


@app.get("/api/orders/{order_id}")
async def get_order(order_id: str):
    if order_id not in db.ORDERS:
        raise HTTPException(status_code=404, detail="Order not found")
    return db.ORDERS[order_id]


@app.post("/api/orders")
async def create_order(order: OrderCreate, current_user: dict = Depends(auth.get_current_user)):
    if order.table_id not in db.TABLES:
        raise HTTPException(status_code=404, detail="Table not found")

    # Build order items
    items = []
    subtotal = 0
    for item in order.items:
        if item.menu_item_id not in db.MENU_ITEMS:
            raise HTTPException(status_code=404, detail=f"Menu item {item.menu_item_id} not found")
        menu_item = db.MENU_ITEMS[item.menu_item_id]
        item_total = menu_item["price"] * item.quantity
        subtotal += item_total
        items.append({
            "menu_item_id": item.menu_item_id,
            "menu_item_name": menu_item["name"],
            "quantity": item.quantity,
            "price": menu_item["price"],
            "total": item_total,
            "notes": item.notes
        })
        # Update times_ordered
        db.MENU_ITEMS[item.menu_item_id]["times_ordered"] += item.quantity

    bill = billing.calculate_bill(subtotal)
    waiter_id = order.waiter_id or current_user["id"]
    waiter_name = current_user["name"]
    if waiter_id in db.USERS:
        waiter_name = db.USERS[waiter_id]["name"]

    order_id = str(uuid.uuid4())[:8]
    table = db.TABLES[order.table_id]

    new_order = {
        "id": order_id,
        "table_id": order.table_id,
        "table_number": table["number"],
        "items": items,
        "status": "pending",
        "waiter_id": waiter_id,
        "waiter_name": waiter_name,
        "subtotal": bill["subtotal"],
        "gst_amount": bill["gst_amount"],
        "discount_amount": 0,
        "total": bill["total"],
        "payment_method": None,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }

    db.ORDERS[order_id] = new_order
    db.TABLES[order.table_id]["status"] = "occupied"
    db.TABLES[order.table_id]["current_order_id"] = order_id

    return new_order


@app.put("/api/orders/{order_id}/items")
async def update_order_items(order_id: str, items: List[OrderItemCreate], current_user: dict = Depends(auth.get_current_user)):
    """Update items in an existing order (add/modify items)."""
    if order_id not in db.ORDERS:
        raise HTTPException(status_code=404, detail="Order not found")

    order = db.ORDERS[order_id]
    if order["status"] in ["completed", "cancelled"]:
        raise HTTPException(status_code=400, detail="Cannot modify completed/cancelled order")

    new_items = []
    subtotal = 0
    for item in items:
        if item.menu_item_id not in db.MENU_ITEMS:
            raise HTTPException(status_code=404, detail=f"Menu item {item.menu_item_id} not found")
        menu_item = db.MENU_ITEMS[item.menu_item_id]
        item_total = menu_item["price"] * item.quantity
        subtotal += item_total
        new_items.append({
            "menu_item_id": item.menu_item_id,
            "menu_item_name": menu_item["name"],
            "quantity": item.quantity,
            "price": menu_item["price"],
            "total": item_total,
            "notes": item.notes
        })

    bill = billing.calculate_bill(subtotal)
    order["items"] = new_items
    order["subtotal"] = bill["subtotal"]
    order["gst_amount"] = bill["gst_amount"]
    order["total"] = bill["total"]
    order["updated_at"] = datetime.now().isoformat()

    return order


@app.put("/api/orders/{order_id}/status")
async def update_order_status(order_id: str, data: OrderStatusUpdate, current_user: dict = Depends(auth.get_current_user)):
    if order_id not in db.ORDERS:
        raise HTTPException(status_code=404, detail="Order not found")

    order = db.ORDERS[order_id]
    order["status"] = data.status.value
    order["updated_at"] = datetime.now().isoformat()

    if data.status == OrderStatus.COMPLETED:
        table_id = order["table_id"]
        if table_id in db.TABLES:
            db.TABLES[table_id]["status"] = "available"
            db.TABLES[table_id]["current_order_id"] = None

    return order


# ==================== BILLING ENDPOINTS ====================

@app.post("/api/billing/checkout")
async def checkout_order(data: BillRequest, current_user: dict = Depends(auth.get_current_user)):
    if data.order_id not in db.ORDERS:
        raise HTTPException(status_code=404, detail="Order not found")

    order = db.ORDERS[data.order_id]
    bill = billing.calculate_bill(order["subtotal"], data.discount_type, data.discount_value)

    order["discount_amount"] = bill["discount_amount"]
    order["gst_amount"] = bill["gst_amount"]
    order["total"] = bill["total"]
    order["payment_method"] = data.payment_method.value
    order["status"] = "completed"
    order["updated_at"] = datetime.now().isoformat()

    # Free up the table
    table_id = order["table_id"]
    if table_id in db.TABLES:
        db.TABLES[table_id]["status"] = "available"
        db.TABLES[table_id]["current_order_id"] = None

    return order


@app.post("/api/billing/split")
async def split_order_bill(data: SplitBillRequest, current_user: dict = Depends(auth.get_current_user)):
    if data.order_id not in db.ORDERS:
        raise HTTPException(status_code=404, detail="Order not found")

    order = db.ORDERS[data.order_id]
    split = billing.split_bill(order["total"], data.split_count)

    return {
        "order": order,
        "split": split
    }


@app.get("/api/billing/{order_id}/pdf")
async def get_bill_pdf(order_id: str):
    if order_id not in db.ORDERS:
        raise HTTPException(status_code=404, detail="Order not found")

    order = db.ORDERS[order_id]
    pdf_bytes = billing.generate_bill_pdf(order)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=bill_{order_id}.pdf"}
    )


# ==================== ANALYTICS ENDPOINTS ====================

@app.get("/api/analytics/revenue")
async def get_revenue(current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    now = datetime.now()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    completed = [o for o in db.ORDERS.values() if o["status"] == "completed"]
    daily_rev = sum(o["total"] for o in completed if o["created_at"] >= today.isoformat())
    weekly_rev = sum(o["total"] for o in completed if o["created_at"] >= week_ago.isoformat())
    monthly_rev = sum(o["total"] for o in completed if o["created_at"] >= month_ago.isoformat())
    total_rev = sum(o["total"] for o in completed)

    return {
        "daily": round(daily_rev, 2),
        "weekly": round(weekly_rev, 2),
        "monthly": round(monthly_rev, 2),
        "total": round(total_rev, 2),
        "order_count": len(completed),
        "avg_order_value": round(total_rev / max(len(completed), 1), 2)
    }


@app.get("/api/analytics/daily-revenue")
async def get_daily_revenue(days: int = 30, current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    """Get revenue broken down by day for charts."""
    now = datetime.now()
    completed = [o for o in db.ORDERS.values() if o["status"] == "completed"]

    daily_data = []
    for i in range(days):
        date = now - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")
        day_orders = [o for o in completed if o["created_at"][:10] == date_str]
        daily_data.append({
            "date": date_str,
            "label": date.strftime("%b %d"),
            "revenue": round(sum(o["total"] for o in day_orders), 2),
            "orders": len(day_orders)
        })

    daily_data.reverse()
    return daily_data


@app.get("/api/analytics/top-items")
async def get_top_items(limit: int = 10, current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    items = list(db.MENU_ITEMS.values())
    items.sort(key=lambda x: x["times_ordered"], reverse=True)
    return items[:limit]


@app.get("/api/analytics/category-sales")
async def get_category_sales(current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    categories = {}
    for item in db.MENU_ITEMS.values():
        cat = item["category"]
        if cat not in categories:
            categories[cat] = {"category": cat, "total_orders": 0, "revenue": 0}
        categories[cat]["total_orders"] += item["times_ordered"]
        categories[cat]["revenue"] += item["price"] * item["times_ordered"]

    return list(categories.values())


@app.get("/api/analytics/staff-performance")
async def get_staff_performance(current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    staff = {}
    completed = [o for o in db.ORDERS.values() if o["status"] == "completed"]

    for order in completed:
        wid = order["waiter_id"]
        if wid not in staff:
            user = db.USERS.get(wid, {"name": "Unknown", "role": "waiter"})
            staff[wid] = {
                "id": wid,
                "name": user["name"],
                "role": user["role"],
                "orders_handled": 0,
                "total_revenue": 0
            }
        staff[wid]["orders_handled"] += 1
        staff[wid]["total_revenue"] += order["total"]

    for s in staff.values():
        s["total_revenue"] = round(s["total_revenue"], 2)
        s["avg_order_value"] = round(s["total_revenue"] / max(s["orders_handled"], 1), 2)

    return list(staff.values())


@app.get("/api/analytics/order-stats")
async def get_order_stats(current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    """Get order statistics by status, payment method, etc."""
    orders = list(db.ORDERS.values())
    completed = [o for o in orders if o["status"] == "completed"]

    # Payment method breakdown
    payment_breakdown = {}
    for o in completed:
        pm = o.get("payment_method", "cash") or "cash"
        if pm not in payment_breakdown:
            payment_breakdown[pm] = {"count": 0, "revenue": 0}
        payment_breakdown[pm]["count"] += 1
        payment_breakdown[pm]["revenue"] += o["total"]

    # Status breakdown
    status_breakdown = {}
    for o in orders:
        s = o["status"]
        if s not in status_breakdown:
            status_breakdown[s] = 0
        status_breakdown[s] += 1

    return {
        "total_orders": len(orders),
        "completed_orders": len(completed),
        "active_orders": len([o for o in orders if o["status"] in ["pending", "preparing", "ready", "served"]]),
        "payment_breakdown": payment_breakdown,
        "status_breakdown": status_breakdown,
        "avg_order_value": round(sum(o["total"] for o in completed) / max(len(completed), 1), 2)
    }


# ==================== SETTINGS ENDPOINTS ====================

@app.get("/api/settings")
async def get_settings(current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    return db.SETTINGS


@app.put("/api/settings")
async def update_settings(data: SettingsUpdate, current_user: dict = Depends(auth.require_role(UserRole.ADMIN))):
    if data.gst_rate is not None:
        db.SETTINGS["gst_rate"] = data.gst_rate
    if data.restaurant_name is not None:
        db.SETTINGS["restaurant_name"] = data.restaurant_name
    if data.restaurant_address is not None:
        db.SETTINGS["restaurant_address"] = data.restaurant_address
    if data.restaurant_phone is not None:
        db.SETTINGS["restaurant_phone"] = data.restaurant_phone
    return db.SETTINGS


# ==================== FRONTEND ROUTES ====================

@app.get("/")
async def serve_login():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/dashboard")
async def serve_dashboard():
    return FileResponse(os.path.join(FRONTEND_DIR, "dashboard.html"))


@app.get("/register")
async def serve_register():
    return FileResponse(os.path.join(FRONTEND_DIR, "register.html"))


# ==================== STARTUP ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
