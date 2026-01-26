from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Float, Integer, DateTime, JSON, select, delete, update
import uuid
import json

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# PostgreSQL connection
DATABASE_URL = os.environ.get('DATABASE_URL', 'postgresql+asyncpg://postgres:postgres@localhost:5432/freshflow_db')
engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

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

# ============= DATABASE MODELS =============

class Base(DeclarativeBase):
    pass

class UserDB(Base):
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(String, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    password: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    role: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

class ProductDB(Base):
    __tablename__ = "products"
    
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, index=True)
    category: Mapped[str] = mapped_column(String, index=True)
    price: Mapped[float] = mapped_column(Float)
    stock: Mapped[int] = mapped_column(Integer)
    unit: Mapped[str] = mapped_column(String, default="pcs")
    low_stock_threshold: Mapped[int] = mapped_column(Integer, default=10)
    image_url: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

class CustomerDB(Base):
    __tablename__ = "customers"
    
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, index=True)
    phone: Mapped[str] = mapped_column(String, index=True)
    email: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

class TransactionDB(Base):
    __tablename__ = "transactions"
    
    id: Mapped[str] = mapped_column(String, primary_key=True)
    items: Mapped[str] = mapped_column(String)  # JSON string
    subtotal: Mapped[float] = mapped_column(Float)
    tax: Mapped[float] = mapped_column(Float)
    total: Mapped[float] = mapped_column(Float)
    cash_received: Mapped[float] = mapped_column(Float)
    change: Mapped[float] = mapped_column(Float)
    customer_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    customer_name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    cashier_id: Mapped[str] = mapped_column(String)
    cashier_name: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)

# ============= PYDANTIC MODELS =============

class UserRole:
    ADMIN = "admin"
    CASHIER = "cashier"
    INVENTORY_MANAGER = "inventory_manager"

class User(BaseModel):
    id: str
    email: EmailStr
    name: str
    role: str
    created_at: datetime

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
    id: str
    name: str
    category: str
    price: float
    stock: int
    unit: str = "pcs"
    low_stock_threshold: int = 10
    image_url: Optional[str] = None
    created_at: datetime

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
    id: str
    name: str
    phone: str
    email: Optional[str] = None
    address: Optional[str] = None
    created_at: datetime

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
    created_at: datetime

class TransactionCreate(BaseModel):
    items: List[TransactionItem]
    subtotal: float
    tax: float
    total: float
    cash_received: float
    change: float
    customer_id: Optional[str] = None
    customer_name: Optional[str] = None

# ============= DATABASE DEPENDENCY =============

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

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

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: AsyncSession = Depends(get_db)):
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
    
    result = await db.execute(select(UserDB).where(UserDB.id == user_id))
    user_db = result.scalar_one_or_none()
    if user_db is None:
        raise credentials_exception
    
    return User(id=user_db.id, email=user_db.email, name=user_db.name, role=user_db.role, created_at=user_db.created_at)

async def require_role(user: User, allowed_roles: List[str]):
    if user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to perform this action"
        )

# ============= AUTH ROUTES =============

@api_router.post("/auth/register", response_model=User)
async def register_user(user_data: UserCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await require_role(current_user, [UserRole.ADMIN])
    
    result = await db.execute(select(UserDB).where(UserDB.email == user_data.email))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user_data.password)
    
    new_user = UserDB(
        id=user_id,
        email=user_data.email,
        password=hashed_password,
        name=user_data.name,
        role=user_data.role,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(new_user)
    await db.commit()
    
    return User(id=new_user.id, email=new_user.email, name=new_user.name, role=new_user.role, created_at=new_user.created_at)

@api_router.post("/auth/login", response_model=Token)
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserDB).where(UserDB.email == user_data.email))
    user_db = result.scalar_one_or_none()
    
    if not user_db or not verify_password(user_data.password, user_db.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    user = User(id=user_db.id, email=user_db.email, name=user_db.name, role=user_db.role, created_at=user_db.created_at)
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
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(ProductDB)
    
    if search:
        query = query.where(ProductDB.name.ilike(f"%{search}%"))
    if category:
        query = query.where(ProductDB.category == category)
    
    result = await db.execute(query)
    products = result.scalars().all()
    
    return [Product(
        id=p.id,
        name=p.name,
        category=p.category,
        price=p.price,
        stock=p.stock,
        unit=p.unit,
        low_stock_threshold=p.low_stock_threshold,
        image_url=p.image_url,
        created_at=p.created_at
    ) for p in products]

@api_router.post("/products", response_model=Product)
async def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await require_role(current_user, [UserRole.ADMIN, UserRole.INVENTORY_MANAGER])
    
    product_id = str(uuid.uuid4())
    new_product = ProductDB(
        id=product_id,
        name=product_data.name,
        category=product_data.category,
        price=product_data.price,
        stock=product_data.stock,
        unit=product_data.unit,
        low_stock_threshold=product_data.low_stock_threshold,
        image_url=product_data.image_url,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(new_product)
    await db.commit()
    
    return Product(
        id=new_product.id,
        name=new_product.name,
        category=new_product.category,
        price=new_product.price,
        stock=new_product.stock,
        unit=new_product.unit,
        low_stock_threshold=new_product.low_stock_threshold,
        image_url=new_product.image_url,
        created_at=new_product.created_at
    )

@api_router.put("/products/{product_id}", response_model=Product)
async def update_product(
    product_id: str,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await require_role(current_user, [UserRole.ADMIN, UserRole.INVENTORY_MANAGER])
    
    update_data = {k: v for k, v in product_data.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    await db.execute(
        update(ProductDB).where(ProductDB.id == product_id).values(**update_data)
    )
    await db.commit()
    
    result = await db.execute(select(ProductDB).where(ProductDB.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return Product(
        id=product.id,
        name=product.name,
        category=product.category,
        price=product.price,
        stock=product.stock,
        unit=product.unit,
        low_stock_threshold=product.low_stock_threshold,
        image_url=product.image_url,
        created_at=product.created_at
    )

@api_router.delete("/products/{product_id}")
async def delete_product(
    product_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await require_role(current_user, [UserRole.ADMIN])
    
    result = await db.execute(delete(ProductDB).where(ProductDB.id == product_id))
    await db.commit()
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return {"message": "Product deleted successfully"}

@api_router.get("/products/low-stock/alerts", response_model=List[Product])
async def get_low_stock_products(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(ProductDB).where(ProductDB.stock <= ProductDB.low_stock_threshold)
    )
    products = result.scalars().all()
    
    return [Product(
        id=p.id,
        name=p.name,
        category=p.category,
        price=p.price,
        stock=p.stock,
        unit=p.unit,
        low_stock_threshold=p.low_stock_threshold,
        image_url=p.image_url,
        created_at=p.created_at
    ) for p in products]

# ============= CUSTOMER ROUTES =============

@api_router.get("/customers", response_model=List[Customer])
async def get_customers(
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(CustomerDB)
    
    if search:
        query = query.where(
            (CustomerDB.name.ilike(f"%{search}%")) | (CustomerDB.phone.ilike(f"%{search}%"))
        )
    
    result = await db.execute(query)
    customers = result.scalars().all()
    
    return [Customer(
        id=c.id,
        name=c.name,
        phone=c.phone,
        email=c.email,
        address=c.address,
        created_at=c.created_at
    ) for c in customers]

@api_router.post("/customers", response_model=Customer)
async def create_customer(
    customer_data: CustomerCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    customer_id = str(uuid.uuid4())
    new_customer = CustomerDB(
        id=customer_id,
        name=customer_data.name,
        phone=customer_data.phone,
        email=customer_data.email,
        address=customer_data.address,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(new_customer)
    await db.commit()
    
    return Customer(
        id=new_customer.id,
        name=new_customer.name,
        phone=new_customer.phone,
        email=new_customer.email,
        address=new_customer.address,
        created_at=new_customer.created_at
    )

@api_router.get("/customers/{customer_id}", response_model=Customer)
async def get_customer(
    customer_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(CustomerDB).where(CustomerDB.id == customer_id))
    customer = result.scalar_one_or_none()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return Customer(
        id=customer.id,
        name=customer.name,
        phone=customer.phone,
        email=customer.email,
        address=customer.address,
        created_at=customer.created_at
    )

# ============= TRANSACTION ROUTES =============

@api_router.post("/transactions", response_model=Transaction)
async def create_transaction(
    transaction_data: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Update product stock
    for item in transaction_data.items:
        result = await db.execute(select(ProductDB).where(ProductDB.id == item.product_id))
        product = result.scalar_one_or_none()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_name} not found")
        
        new_stock = product.stock - item.quantity
        if new_stock < 0:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {item.product_name}")
        
        await db.execute(
            update(ProductDB).where(ProductDB.id == item.product_id).values(stock=new_stock)
        )
    
    transaction_id = str(uuid.uuid4())
    items_json = json.dumps([item.model_dump() for item in transaction_data.items])
    
    new_transaction = TransactionDB(
        id=transaction_id,
        items=items_json,
        subtotal=transaction_data.subtotal,
        tax=transaction_data.tax,
        total=transaction_data.total,
        cash_received=transaction_data.cash_received,
        change=transaction_data.change,
        customer_id=transaction_data.customer_id,
        customer_name=transaction_data.customer_name,
        cashier_id=current_user.id,
        cashier_name=current_user.name,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(new_transaction)
    await db.commit()
    
    return Transaction(
        id=new_transaction.id,
        items=[TransactionItem(**item) for item in json.loads(new_transaction.items)],
        subtotal=new_transaction.subtotal,
        tax=new_transaction.tax,
        total=new_transaction.total,
        cash_received=new_transaction.cash_received,
        change=new_transaction.change,
        customer_id=new_transaction.customer_id,
        customer_name=new_transaction.customer_name,
        cashier_id=new_transaction.cashier_id,
        cashier_name=new_transaction.cashier_name,
        created_at=new_transaction.created_at
    )

@api_router.get("/transactions", response_model=List[Transaction])
async def get_transactions(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(TransactionDB).order_by(TransactionDB.created_at.desc())
    
    if from_date:
        query = query.where(TransactionDB.created_at >= datetime.fromisoformat(from_date))
    if to_date:
        query = query.where(TransactionDB.created_at <= datetime.fromisoformat(to_date))
    
    result = await db.execute(query)
    transactions = result.scalars().all()
    
    return [Transaction(
        id=t.id,
        items=[TransactionItem(**item) for item in json.loads(t.items)],
        subtotal=t.subtotal,
        tax=t.tax,
        total=t.total,
        cash_received=t.cash_received,
        change=t.change,
        customer_id=t.customer_id,
        customer_name=t.customer_name,
        cashier_id=t.cashier_id,
        cashier_name=t.cashier_name,
        created_at=t.created_at
    ) for t in transactions]

@api_router.get("/transactions/{transaction_id}", response_model=Transaction)
async def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(TransactionDB).where(TransactionDB.id == transaction_id))
    transaction = result.scalar_one_or_none()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return Transaction(
        id=transaction.id,
        items=[TransactionItem(**item) for item in json.loads(transaction.items)],
        subtotal=transaction.subtotal,
        tax=transaction.tax,
        total=transaction.total,
        cash_received=transaction.cash_received,
        change=transaction.change,
        customer_id=transaction.customer_id,
        customer_name=transaction.customer_name,
        cashier_id=transaction.cashier_id,
        cashier_name=transaction.cashier_name,
        created_at=transaction.created_at
    )

# ============= ANALYTICS ROUTES =============

@api_router.get("/analytics/summary")
async def get_analytics_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = now - timedelta(days=7)
    month_start = now - timedelta(days=30)
    
    result = await db.execute(select(TransactionDB))
    all_transactions = result.scalars().all()
    
    today_sales = sum(t.total for t in all_transactions if t.created_at >= today_start)
    week_sales = sum(t.total for t in all_transactions if t.created_at >= week_start)
    month_sales = sum(t.total for t in all_transactions if t.created_at >= month_start)
    
    today_count = len([t for t in all_transactions if t.created_at >= today_start])
    week_count = len([t for t in all_transactions if t.created_at >= week_start])
    month_count = len([t for t in all_transactions if t.created_at >= month_start])
    
    products_result = await db.execute(select(ProductDB))
    total_products = len(products_result.scalars().all())
    
    customers_result = await db.execute(select(CustomerDB))
    total_customers = len(customers_result.scalars().all())
    
    return {
        "today": {"sales": today_sales, "transactions": today_count},
        "week": {"sales": week_sales, "transactions": week_count},
        "month": {"sales": month_sales, "transactions": month_count},
        "total_products": total_products,
        "total_customers": total_customers
    }

@api_router.get("/analytics/top-products")
async def get_top_products(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(TransactionDB))
    transactions = result.scalars().all()
    
    product_sales = {}
    for transaction in transactions:
        items = json.loads(transaction.items)
        for item in items:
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
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    start_date = (now - timedelta(days=days)).replace(hour=0, minute=0, second=0, microsecond=0)
    
    result = await db.execute(select(TransactionDB))
    transactions = result.scalars().all()
    
    daily_revenue = {}
    for i in range(days):
        date = (start_date + timedelta(days=i)).date()
        daily_revenue[str(date)] = 0
    
    for transaction in transactions:
        if transaction.created_at >= start_date:
            date_key = str(transaction.created_at.date())
            if date_key in daily_revenue:
                daily_revenue[date_key] += transaction.total
    
    chart_data = [{'date': date, 'revenue': revenue} for date, revenue in sorted(daily_revenue.items())]
    return chart_data

# ============= USER MANAGEMENT ROUTES =============

@api_router.get("/users", response_model=List[User])
async def get_users(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await require_role(current_user, [UserRole.ADMIN])
    
    result = await db.execute(select(UserDB))
    users = result.scalars().all()
    
    return [User(
        id=u.id,
        email=u.email,
        name=u.name,
        role=u.role,
        created_at=u.created_at
    ) for u in users]

@api_router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await require_role(current_user, [UserRole.ADMIN])
    
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    result = await db.execute(delete(UserDB).where(UserDB.id == user_id))
    await db.commit()
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}

# ============= SEED DATA =============

@api_router.post("/seed")
async def seed_database(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserDB))
    if result.scalars().first():
        return {"message": "Database already seeded"}
    
    # Create admin user
    admin_id = str(uuid.uuid4())
    admin = UserDB(
        id=admin_id,
        email="admin@freshflow.com",
        password=get_password_hash("admin123"),
        name="Admin User",
        role=UserRole.ADMIN,
        created_at=datetime.now(timezone.utc)
    )
    db.add(admin)
    
    # Create cashier
    cashier_id = str(uuid.uuid4())
    cashier = UserDB(
        id=cashier_id,
        email="cashier@freshflow.com",
        password=get_password_hash("cashier123"),
        name="Cashier User",
        role=UserRole.CASHIER,
        created_at=datetime.now(timezone.utc)
    )
    db.add(cashier)
    
    # Create sample products
    products_data = [
        {"name": "Whole Wheat Bread", "category": "Bakery", "price": 45, "stock": 50, "unit": "pcs", "image_url": "https://images.unsplash.com/photo-1628697639527-e370a51de205?w=400"},
        {"name": "Croissant", "category": "Bakery", "price": 35, "stock": 30, "unit": "pcs", "image_url": "https://images.unsplash.com/photo-1736520537688-1f1f06b71605?w=400"},
        {"name": "Chocolate Cake", "category": "Bakery", "price": 450, "stock": 8, "unit": "pcs", "image_url": "https://images.unsplash.com/photo-1730626649586-cd12ba5f6c02?w=400"},
        {"name": "Fresh Milk", "category": "Dairy", "price": 60, "stock": 100, "unit": "ltr", "image_url": "https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400"},
        {"name": "Cheddar Cheese", "category": "Dairy", "price": 280, "stock": 25, "unit": "kg", "image_url": "https://images.unsplash.com/photo-1714658367743-87400a376b1f?w=400"},
        {"name": "Tomatoes", "category": "Vegetables", "price": 40, "stock": 80, "unit": "kg", "image_url": "https://images.unsplash.com/photo-1542838132-92c53300491e?w=400"},
        {"name": "Onions", "category": "Vegetables", "price": 30, "stock": 120, "unit": "kg", "image_url": "https://images.unsplash.com/photo-1508313880080-c4bef43d8e66?w=400"},
        {"name": "Bananas", "category": "Fruits", "price": 50, "stock": 60, "unit": "dozen", "image_url": "https://images.unsplash.com/photo-1610832958506-aa56368176cf?w=400"},
        {"name": "Apples", "category": "Fruits", "price": 150, "stock": 40, "unit": "kg", "image_url": "https://images.unsplash.com/photo-1567306226416-28f0efdc88ce?w=400"},
        {"name": "Orange Juice", "category": "Beverages", "price": 80, "stock": 45, "unit": "ltr", "image_url": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400"},
    ]
    
    for p_data in products_data:
        product = ProductDB(
            id=str(uuid.uuid4()),
            **p_data,
            low_stock_threshold=10,
            created_at=datetime.now(timezone.utc)
        )
        db.add(product)
    
    await db.commit()
    
    return {
        "message": "Database seeded successfully",
        "credentials": {
            "admin": {"email": "admin@freshflow.com", "password": "admin123"},
            "cashier": {"email": "cashier@freshflow.com", "password": "cashier123"}
        }
    }

# ============= STARTUP EVENT =============

@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")

@app.on_event("shutdown")
async def shutdown_event():
    await engine.dispose()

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
