# FreshFlow POS - Bakery & Groceries Billing System (PostgreSQL Version)

A complete point-of-sale billing system built with FastAPI (PostgreSQL), React, and TailwindCSS.

## Features

✅ **User Authentication & Role-Based Access Control**
- Admin, Cashier, and Inventory Manager roles
- JWT-based authentication

✅ **Point of Sale (POS)**
- Product search and filtering by category
- Real-time cart management
- Cash payment processing
- Invoice generation

✅ **Inventory Management**
- Add, edit, delete products
- Stock tracking with low stock alerts
- Category management

✅ **Customer Management**
- Customer database
- Purchase history tracking

✅ **Sales Reports & Analytics**
- Daily, weekly, monthly sales summary
- Revenue charts
- Top selling products
- Transaction history

✅ **User Management** (Admin only)
- Create users with different roles
- Manage user accounts

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Relational database
- **SQLAlchemy** - Async ORM with asyncpg
- **JWT** - Authentication
- **Bcrypt** - Password hashing

### Frontend
- **React 19** - UI framework
- **TailwindCSS** - Styling
- **Recharts** - Data visualization
- **Axios** - HTTP client
- **React Router** - Navigation

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 12+
- Yarn package manager

## Installation

### 1. Clone or Download the Project

Create a new directory and copy all files:

```bash
mkdir freshflow-pos
cd freshflow-pos
```

### 2. Setup PostgreSQL Database

Install PostgreSQL if not already installed:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# macOS
brew install postgresql

# Windows
# Download from https://www.postgresql.org/download/windows/
```

Start PostgreSQL service:

```bash
# Ubuntu/Debian
sudo service postgresql start

# macOS
brew services start postgresql

# Windows
# PostgreSQL service starts automatically
```

Create database and user:

```bash
sudo -u postgres psql

# In PostgreSQL prompt:
CREATE DATABASE freshflow_db;
ALTER USER postgres PASSWORD 'postgres';
\q
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create `.env` file in `backend/` directory:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/freshflow_db
CORS_ORIGINS=*
JWT_SECRET_KEY=your-secret-key-change-in-production
```

**Important:** Change the `DATABASE_URL` connection string to match your PostgreSQL setup:
- Replace `postgres` (first one) with your PostgreSQL username
- Replace `postgres` (second one) with your PostgreSQL password
- Replace `localhost:5432` if using different host/port
- Replace `freshflow_db` with your database name

### 5. Run Backend

```bash
# Make sure you're in backend/ directory with venv activated
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

The backend will automatically create all database tables on startup.

### 6. Seed Database with Sample Data

In another terminal:

```bash
curl -X POST http://localhost:8001/api/seed
```

This creates:
- 2 users (admin and cashier)
- 10 sample products

### 7. Frontend Setup

```bash
cd ../frontend

# Install dependencies
yarn install
```

Create `.env` file in `frontend/` directory:

```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

### 8. Run Frontend

```bash
yarn start
```

Frontend will start at `http://localhost:3000`

## Default Login Credentials

After seeding the database, use these credentials:

**Admin Account:**
- Email: `admin@freshflow.com`
- Password: `admin123`

**Cashier Account:**
- Email: `cashier@freshflow.com`
- Password: `cashier123`

## Database Schema

### Tables

1. **users** - User accounts with roles
2. **products** - Product inventory
3. **customers** - Customer information
4. **transactions** - Sales transactions with items (JSON)

### Key Features

- Async database operations using SQLAlchemy + asyncpg
- Automatic table creation on startup
- JSONB field for transaction items
- Indexed fields for fast queries

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - Create new user (Admin only)
- `GET /api/auth/me` - Get current user

### Products
- `GET /api/products` - List all products
- `POST /api/products` - Add product
- `PUT /api/products/{id}` - Update product
- `DELETE /api/products/{id}` - Delete product
- `GET /api/products/low-stock/alerts` - Low stock products

### Customers
- `GET /api/customers` - List customers
- `POST /api/customers` - Add customer
- `GET /api/customers/{id}` - Get customer details

### Transactions
- `POST /api/transactions` - Create transaction
- `GET /api/transactions` - List transactions
- `GET /api/transactions/{id}` - Get transaction details

### Analytics
- `GET /api/analytics/summary` - Sales summary
- `GET /api/analytics/top-products` - Top selling products
- `GET /api/analytics/revenue` - Revenue chart data

### Users (Admin only)
- `GET /api/users` - List all users
- `DELETE /api/users/{id}` - Delete user

## Project Structure

```
freshflow-pos/
├── backend/
│   ├── server.py           # Main FastAPI application
│   ├── requirements.txt    # Python dependencies
│   └── .env               # Environment variables
│
├── frontend/
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   ├── pages/         # Page components
│   │   │   ├── Login.js
│   │   │   ├── Dashboard.js
│   │   │   ├── POS.js
│   │   │   ├── Inventory.js
│   │   │   ├── Customers.js
│   │   │   ├── Reports.js
│   │   │   ├── Users.js
│   │   │   └── Invoice.js
│   │   ├── components/    # Reusable components
│   │   ├── context/       # Auth context
│   │   └── utils/         # API client
│   ├── package.json       # Node dependencies
│   └── .env              # Environment variables
│
└── README_POSTGRESQL.md   # This file
```

## PostgreSQL Specific Notes

### Advantages of PostgreSQL
- ✅ ACID compliance for reliable transactions
- ✅ Strong data integrity with constraints
- ✅ Better for complex queries and reporting
- ✅ Built-in full-text search
- ✅ JSON/JSONB support for flexible data
- ✅ Excellent performance for analytics

### Connection String Format

```
postgresql+asyncpg://username:password@host:port/database_name
```

### Common PostgreSQL Commands

```bash
# Connect to database
psql -U postgres -d freshflow_db

# List all tables
\dt

# View table structure
\d table_name

# Count records
SELECT COUNT(*) FROM users;

# Backup database
pg_dump -U postgres freshflow_db > backup.sql

# Restore database
psql -U postgres freshflow_db < backup.sql
```

## Deployment

### Backend Deployment

1. Update `.env` with production database URL
2. Change `JWT_SECRET_KEY` to a strong random key
3. Set appropriate CORS origins
4. Use a production ASGI server (already using uvicorn)

### Frontend Deployment

1. Update `.env` with production backend URL
2. Build for production:
   ```bash
   yarn build
   ```
3. Deploy `build/` folder to your hosting service

### Database Migration (Optional)

For production, consider using Alembic for database migrations:

```bash
# Initialize Alembic (already installed)
alembic init alembic

# Generate migration
alembic revision --autogenerate -m "Initial migration"

# Apply migration
alembic upgrade head
```

## Troubleshooting

### PostgreSQL Connection Issues

1. **Can't connect to PostgreSQL:**
   ```bash
   # Check if PostgreSQL is running
   sudo service postgresql status
   
   # Start PostgreSQL
   sudo service postgresql start
   ```

2. **Authentication failed:**
   - Check username/password in DATABASE_URL
   - Verify PostgreSQL pg_hba.conf settings

3. **Database doesn't exist:**
   ```bash
   sudo -u postgres psql -c "CREATE DATABASE freshflow_db;"
   ```

### Backend Issues

1. **Module not found:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Database tables not created:**
   - Tables are created automatically on first run
   - Check DATABASE_URL is correct
   - Check PostgreSQL is running

### Frontend Issues

1. **Can't connect to backend:**
   - Verify backend is running on port 8001
   - Check REACT_APP_BACKEND_URL in .env

## License

MIT License - Feel free to use this project for personal or commercial purposes.

## Support

For issues and questions, please check the troubleshooting section above.

## Credits

Built with ❤️ using FastAPI, React, PostgreSQL, and TailwindCSS.
Design system inspired by FreshFlow design guidelines.
