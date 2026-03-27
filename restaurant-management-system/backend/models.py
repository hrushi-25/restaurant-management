"""
Pydantic models for the Restaurant Management System
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime
import uuid


class UserRole(str, Enum):
    ADMIN = "admin"
    CHEF = "chef"
    WAITER = "waiter"


class OrderStatus(str, Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    READY = "ready"
    SERVED = "served"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PaymentMethod(str, Enum):
    CASH = "cash"
    UPI = "upi"
    CARD = "card"


class TableStatus(str, Enum):
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    RESERVED = "reserved"


class Category(str, Enum):
    VEG = "veg"
    NON_VEG = "non-veg"
    DRINKS = "drinks"
    DESSERTS = "desserts"
    STARTERS = "starters"


# --- Request/Response Models ---

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: UserRole


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: UserRole
    created_at: str
    is_active: bool = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class MenuItemCreate(BaseModel):
    name: str
    description: str = ""
    price: float
    category: Category
    image_url: str = ""
    is_available: bool = True


class MenuItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category: Optional[Category] = None
    image_url: Optional[str] = None
    is_available: Optional[bool] = None


class MenuItemResponse(BaseModel):
    id: str
    name: str
    description: str
    price: float
    category: Category
    image_url: str
    is_available: bool
    times_ordered: int = 0


class OrderItemCreate(BaseModel):
    menu_item_id: str
    quantity: int = 1
    notes: str = ""


class OrderCreate(BaseModel):
    table_id: str
    items: List[OrderItemCreate]
    waiter_id: str = ""


class OrderItemResponse(BaseModel):
    menu_item_id: str
    menu_item_name: str
    quantity: int
    price: float
    total: float
    notes: str = ""


class OrderResponse(BaseModel):
    id: str
    table_id: str
    table_number: int
    items: List[OrderItemResponse]
    status: OrderStatus
    waiter_id: str
    waiter_name: str
    subtotal: float
    gst_amount: float
    discount_amount: float
    total: float
    payment_method: Optional[PaymentMethod] = None
    created_at: str
    updated_at: str


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class BillRequest(BaseModel):
    order_id: str
    discount_type: Optional[str] = None  # "fixed" or "percentage"
    discount_value: float = 0
    payment_method: PaymentMethod = PaymentMethod.CASH


class SplitBillRequest(BaseModel):
    order_id: str
    split_count: int = 2
    payment_method: PaymentMethod = PaymentMethod.CASH


class TableResponse(BaseModel):
    id: str
    number: int
    capacity: int
    status: TableStatus
    current_order_id: Optional[str] = None


class SettingsUpdate(BaseModel):
    gst_rate: Optional[float] = None
    restaurant_name: Optional[str] = None
    restaurant_address: Optional[str] = None
    restaurant_phone: Optional[str] = None


class RevenueResponse(BaseModel):
    daily: float
    weekly: float
    monthly: float
    total: float
    order_count: int
    avg_order_value: float


class StaffPerformance(BaseModel):
    id: str
    name: str
    role: UserRole
    orders_handled: int
    total_revenue: float
    avg_order_value: float
