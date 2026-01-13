from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours

security = HTTPBearer()

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# ============= MODELS =============

class UserRole:
    ADMIN = "admin"
    CASHIER = "cashier"
    INVENTORY_MANAGER = "inventory_manager"

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    email: EmailStr
    name: str
    role: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str = UserRole.CASHIER

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: User

class Product(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    category: str
    price: float
    stock: int
    unit: str = "pcs"
    low_stock_threshold: int = 10
    image_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProductCreate(BaseModel):
    name: str
    category: str
    price: float
    stock: int
    unit: str = "pcs"
    low_stock_threshold: int = 10
    image_url: Optional[str] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    unit: Optional[str] = None
    low_stock_threshold: Optional[int] = None
    image_url: Optional[str] = None

class Customer(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    phone: str
    email: Optional[str] = None
    address: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CustomerCreate(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    address: Optional[str] = None

class TransactionItem(BaseModel):
    product_id: str
    product_name: str
    quantity: int
    unit_price: float
    total: float

class Transaction(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    items: List[TransactionItem]
    subtotal: float
    tax: float
    total: float
    cash_received: float
    change: float
    customer_id: Optional[str] = None
    customer_name: Optional[str] = None
    cashier_id: str
    cashier_name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TransactionCreate(BaseModel):
    items: List[TransactionItem]
    subtotal: float
    tax: float
    total: float
    cash_received: float
    change: float
    customer_id: Optional[str] = None
    customer_name: Optional[str] = None

# ============= AUTH HELPERS =============

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
    if user_doc is None:
        raise credentials_exception
    
    if isinstance(user_doc['created_at'], str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
    return User(**user_doc)

async def require_role(user: User, allowed_roles: List[str]):
    if user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to perform this action"
        )

# ============= AUTH ROUTES =============

@api_router.post("/auth/register", response_model=User)
async def register_user(user_data: UserCreate, current_user: User = Depends(get_current_user)):
    await require_role(current_user, [UserRole.ADMIN])
    
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    import uuid
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user_data.password)
    
    user = User(
        id=user_id,
        email=user_data.email,
        name=user_data.name,
        role=user_data.role
    )
    
    doc = user.model_dump()
    doc['password'] = hashed_password
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.users.insert_one(doc)
    return user

@api_router.post("/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    user_doc = await db.users.find_one({"email": user_data.email}, {"_id": 0})
    if not user_doc or not verify_password(user_data.password, user_doc['password']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if isinstance(user_doc['created_at'], str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
    user = User(**{k: v for k, v in user_doc.items() if k != 'password'})
    access_token = create_access_token(data={"sub": user.id})
    
    return Token(access_token=access_token, token_type="bearer", user=user)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

# ============= PRODUCT ROUTES =============

@api_router.get("/products", response_model=List[Product])
async def get_products(
    search: Optional[str] = None,
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {}
    if search:
        query['name'] = {'$regex': search, '$options': 'i'}
    if category:
        query['category'] = category
    
    products = await db.products.find(query, {"_id": 0}).to_list(1000)
    
    for product in products:
        if isinstance(product['created_at'], str):
            product['created_at'] = datetime.fromisoformat(product['created_at'])
    
    return products

@api_router.post("/products", response_model=Product)
async def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_user)
):
    await require_role(current_user, [UserRole.ADMIN, UserRole.INVENTORY_MANAGER])
    
    import uuid
    product_id = str(uuid.uuid4())
    
    product = Product(id=product_id, **product_data.model_dump())
    doc = product.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.products.insert_one(doc)
    return product

@api_router.put("/products/{product_id}", response_model=Product)
async def update_product(
    product_id: str,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_user)
):
    await require_role(current_user, [UserRole.ADMIN, UserRole.INVENTORY_MANAGER])
    
    update_data = {k: v for k, v in product_data.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    result = await db.products.update_one({"id": product_id}, {"$set": update_data})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product_doc = await db.products.find_one({"id": product_id}, {"_id": 0})
    if isinstance(product_doc['created_at'], str):
        product_doc['created_at'] = datetime.fromisoformat(product_doc['created_at'])
    
    return Product(**product_doc)

@api_router.delete("/products/{product_id}")
async def delete_product(
    product_id: str,
    current_user: User = Depends(get_current_user)
):
    await require_role(current_user, [UserRole.ADMIN])
    
    result = await db.products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return {"message": "Product deleted successfully"}

@api_router.get("/products/low-stock/alerts", response_model=List[Product])
async def get_low_stock_products(current_user: User = Depends(get_current_user)):
    products = await db.products.find({}, {"_id": 0}).to_list(1000)
    
    low_stock = []
    for product in products:
        if isinstance(product['created_at'], str):
            product['created_at'] = datetime.fromisoformat(product['created_at'])
        if product['stock'] <= product.get('low_stock_threshold', 10):
            low_stock.append(Product(**product))
    
    return low_stock

# ============= CUSTOMER ROUTES =============

@api_router.get("/customers", response_model=List[Customer])
async def get_customers(
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {}
    if search:
        query['$or'] = [
            {'name': {'$regex': search, '$options': 'i'}},
            {'phone': {'$regex': search, '$options': 'i'}}
        ]
    
    customers = await db.customers.find(query, {"_id": 0}).to_list(1000)
    
    for customer in customers:
        if isinstance(customer['created_at'], str):
            customer['created_at'] = datetime.fromisoformat(customer['created_at'])
    
    return customers

@api_router.post("/customers", response_model=Customer)
async def create_customer(
    customer_data: CustomerCreate,
    current_user: User = Depends(get_current_user)
):
    import uuid
    customer_id = str(uuid.uuid4())
    
    customer = Customer(id=customer_id, **customer_data.model_dump())
    doc = customer.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.customers.insert_one(doc)
    return customer

@api_router.get("/customers/{customer_id}", response_model=Customer)
async def get_customer(
    customer_id: str,
    current_user: User = Depends(get_current_user)
):
    customer_doc = await db.customers.find_one({"id": customer_id}, {"_id": 0})
    if not customer_doc:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    if isinstance(customer_doc['created_at'], str):
        customer_doc['created_at'] = datetime.fromisoformat(customer_doc['created_at'])
    
    return Customer(**customer_doc)

# ============= TRANSACTION ROUTES =============

@api_router.post("/transactions", response_model=Transaction)
async def create_transaction(
    transaction_data: TransactionCreate,
    current_user: User = Depends(get_current_user)
):
    import uuid
    transaction_id = str(uuid.uuid4())
    
    # Update product stock
    for item in transaction_data.items:
        product = await db.products.find_one({"id": item.product_id})
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_name} not found")
        
        new_stock = product['stock'] - item.quantity
        if new_stock < 0:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {item.product_name}")
        
        await db.products.update_one(
            {"id": item.product_id},
            {"$set": {"stock": new_stock}}
        )
    
    transaction = Transaction(
        id=transaction_id,
        cashier_id=current_user.id,
        cashier_name=current_user.name,
        **transaction_data.model_dump()
    )
    
    doc = transaction.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.transactions.insert_one(doc)
    return transaction

@api_router.get("/transactions", response_model=List[Transaction])
async def get_transactions(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {}
    if from_date or to_date:
        query['created_at'] = {}
        if from_date:
            query['created_at']['$gte'] = from_date
        if to_date:
            query['created_at']['$lte'] = to_date
    
    transactions = await db.transactions.find(query, {"_id": 0}).sort("created_at", -1).to_list(1000)
    
    for transaction in transactions:
        if isinstance(transaction['created_at'], str):
            transaction['created_at'] = datetime.fromisoformat(transaction['created_at'])
    
    return transactions

@api_router.get("/transactions/{transaction_id}", response_model=Transaction)
async def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_user)
):
    transaction_doc = await db.transactions.find_one({"id": transaction_id}, {"_id": 0})
    if not transaction_doc:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    if isinstance(transaction_doc['created_at'], str):
        transaction_doc['created_at'] = datetime.fromisoformat(transaction_doc['created_at'])
    
    return Transaction(**transaction_doc)

# ============= ANALYTICS ROUTES =============

@api_router.get("/analytics/summary")
async def get_analytics_summary(current_user: User = Depends(get_current_user)):
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    week_start = (now - timedelta(days=7)).isoformat()
    month_start = (now - timedelta(days=30)).isoformat()
    
    all_transactions = await db.transactions.find({}, {"_id": 0}).to_list(10000)
    
    today_sales = sum(t['total'] for t in all_transactions if t['created_at'] >= today_start)
    week_sales = sum(t['total'] for t in all_transactions if t['created_at'] >= week_start)
    month_sales = sum(t['total'] for t in all_transactions if t['created_at'] >= month_start)
    
    today_count = len([t for t in all_transactions if t['created_at'] >= today_start])
    week_count = len([t for t in all_transactions if t['created_at'] >= week_start])
    month_count = len([t for t in all_transactions if t['created_at'] >= month_start])
    
    total_products = await db.products.count_documents({})
    total_customers = await db.customers.count_documents({})
    
    return {
        "today": {"sales": today_sales, "transactions": today_count},
        "week": {"sales": week_sales, "transactions": week_count},
        "month": {"sales": month_sales, "transactions": month_count},
        "total_products": total_products,
        "total_customers": total_customers
    }

@api_router.get("/analytics/top-products")
async def get_top_products(limit: int = 10, current_user: User = Depends(get_current_user)):
    transactions = await db.transactions.find({}, {"_id": 0}).to_list(10000)
    
    product_sales = {}
    for transaction in transactions:
        for item in transaction['items']:
            pid = item['product_id']
            if pid not in product_sales:
                product_sales[pid] = {
                    'product_id': pid,
                    'product_name': item['product_name'],
                    'quantity_sold': 0,
                    'revenue': 0
                }
            product_sales[pid]['quantity_sold'] += item['quantity']
            product_sales[pid]['revenue'] += item['total']
    
    top_products = sorted(product_sales.values(), key=lambda x: x['revenue'], reverse=True)[:limit]
    return top_products

@api_router.get("/analytics/revenue")
async def get_revenue_chart(
    days: int = 7,
    current_user: User = Depends(get_current_user)
):
    now = datetime.now(timezone.utc)
    start_date = (now - timedelta(days=days)).replace(hour=0, minute=0, second=0, microsecond=0)
    
    transactions = await db.transactions.find({}, {"_id": 0}).to_list(10000)
    
    daily_revenue = {}
    for i in range(days):
        date = (start_date + timedelta(days=i)).date()
        daily_revenue[str(date)] = 0
    
    for transaction in transactions:
        trans_date = datetime.fromisoformat(transaction['created_at']) if isinstance(transaction['created_at'], str) else transaction['created_at']
        if trans_date >= start_date:
            date_key = str(trans_date.date())
            if date_key in daily_revenue:
                daily_revenue[date_key] += transaction['total']
    
    chart_data = [{'date': date, 'revenue': revenue} for date, revenue in sorted(daily_revenue.items())]
    return chart_data

# ============= USER MANAGEMENT ROUTES =============

@api_router.get("/users", response_model=List[User])
async def get_users(current_user: User = Depends(get_current_user)):
    await require_role(current_user, [UserRole.ADMIN])
    
    users = await db.users.find({}, {"_id": 0, "password": 0}).to_list(1000)
    
    for user in users:
        if isinstance(user['created_at'], str):
            user['created_at'] = datetime.fromisoformat(user['created_at'])
    
    return users

@api_router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_user)
):
    await require_role(current_user, [UserRole.ADMIN])
    
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    result = await db.users.delete_one({"id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}

# ============= SEED DATA =============

@api_router.post("/seed")
async def seed_database():
    # Check if already seeded
    user_count = await db.users.count_documents({})
    if user_count > 0:
        return {"message": "Database already seeded"}
    
    import uuid
    
    # Create admin user
    admin_id = str(uuid.uuid4())
    admin = {
        "id": admin_id,
        "email": "admin@freshflow.com",
        "password": get_password_hash("admin123"),
        "name": "Admin User",
        "role": UserRole.ADMIN,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(admin)
    
    # Create cashier
    cashier_id = str(uuid.uuid4())
    cashier = {
        "id": cashier_id,
        "email": "cashier@freshflow.com",
        "password": get_password_hash("cashier123"),
        "name": "Cashier User",
        "role": UserRole.CASHIER,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(cashier)
    
    # Create sample products
    products_data = [
        {"id": str(uuid.uuid4()), "name": "Whole Wheat Bread", "category": "Bakery", "price": 45, "stock": 50, "unit": "pcs", "low_stock_threshold": 10, "image_url": "https://images.unsplash.com/photo-1628697639527-e370a51de205?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Croissant", "category": "Bakery", "price": 35, "stock": 30, "unit": "pcs", "low_stock_threshold": 5, "image_url": "https://images.unsplash.com/photo-1736520537688-1f1f06b71605?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Chocolate Cake", "category": "Bakery", "price": 450, "stock": 8, "unit": "pcs", "low_stock_threshold": 3, "image_url": "https://images.unsplash.com/photo-1730626649586-cd12ba5f6c02?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Fresh Milk", "category": "Dairy", "price": 60, "stock": 100, "unit": "ltr", "low_stock_threshold": 20, "image_url": "https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Cheddar Cheese", "category": "Dairy", "price": 280, "stock": 25, "unit": "kg", "low_stock_threshold": 5, "image_url": "https://images.unsplash.com/photo-1714658367743-87400a376b1f?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Tomatoes", "category": "Vegetables", "price": 40, "stock": 80, "unit": "kg", "low_stock_threshold": 15, "image_url": "https://images.unsplash.com/photo-1542838132-92c53300491e?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Onions", "category": "Vegetables", "price": 30, "stock": 120, "unit": "kg", "low_stock_threshold": 20, "image_url": "https://images.unsplash.com/photo-1508313880080-c4bef43d8e66?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Bananas", "category": "Fruits", "price": 50, "stock": 60, "unit": "dozen", "low_stock_threshold": 10, "image_url": "https://images.unsplash.com/photo-1610832958506-aa56368176cf?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Apples", "category": "Fruits", "price": 150, "stock": 40, "unit": "kg", "low_stock_threshold": 8, "image_url": "https://images.unsplash.com/photo-1567306226416-28f0efdc88ce?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "name": "Orange Juice", "category": "Beverages", "price": 80, "stock": 45, "unit": "ltr", "low_stock_threshold": 10, "image_url": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400", "created_at": datetime.now(timezone.utc).isoformat()},
    ]
    await db.products.insert_many(products_data)
    
    return {
        "message": "Database seeded successfully",
        "credentials": {
            "admin": {"email": "admin@freshflow.com", "password": "admin123"},
            "cashier": {"email": "cashier@freshflow.com", "password": "cashier123"}
        }
    }

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
