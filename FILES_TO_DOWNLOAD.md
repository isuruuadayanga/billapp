# FreshFlow POS - Complete File List for Manual Download

## Instructions
Copy each file below to recreate the project on your local machine.

---

## Backend Files (Create `backend/` directory)

### 1. backend/server.py
**Location:** `/app/backend/server.py`
**View command:** Use the view_file tool or check the file at the path above

### 2. backend/requirements.txt
```txt
fastapi==0.110.1
uvicorn==0.25.0
boto3>=1.34.129
requests-oauthlib>=2.0.0
cryptography>=42.0.8
python-dotenv>=1.0.1
pydantic>=2.6.4
email-validator>=2.2.0
pyjwt>=2.10.1
bcrypt==4.1.3
passlib>=1.7.4
tzdata>=2024.2
pytest>=8.0.0
black>=24.1.1
isort>=5.13.2
flake8>=7.0.0
mypy>=1.8.0
python-jose>=3.3.0
requests>=2.31.0
pandas>=2.2.0
numpy>=1.26.0
python-multipart>=0.0.9
jq>=1.6.0
typer>=0.9.0
emergentintegrations==0.1.0
sqlalchemy==2.0.46
asyncpg==0.31.0
psycopg2-binary==2.9.11
alembic==1.18.1
greenlet==3.3.1
Mako==1.3.10
```

### 3. backend/.env
```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/freshflow_db
CORS_ORIGINS=*
JWT_SECRET_KEY=your-secret-key-change-in-production
```

---

## Frontend Files (Create `frontend/` directory)

### 4. frontend/package.json
**Location:** `/app/frontend/package.json`
*Already complete - view at the path above*

### 5. frontend/tailwind.config.js
**Location:** `/app/frontend/tailwind.config.js`
*Already complete - view at the path above*

### 6. frontend/postcss.config.js
```js
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

### 7. frontend/craco.config.js
```js
const path = require('path');

module.exports = {
  webpack: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
};
```

### 8. frontend/.env
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

### 9. frontend/public/index.html
```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="#000000" />
    <meta name="description" content="FreshFlow POS - Bakery & Groceries Billing System" />
    <title>FreshFlow POS</title>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
  </body>
</html>
```

### 10. frontend/src/index.js
```js
import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

### 11. frontend/src/index.css
**Location:** `/app/frontend/src/index.css`

### 12. frontend/src/App.js
**Location:** `/app/frontend/src/App.js`

### 13. frontend/src/App.css
**Location:** `/app/frontend/src/App.css`

---

## Frontend Context & Utils

### 14. frontend/src/context/AuthContext.js
**Location:** `/app/frontend/src/context/AuthContext.js`

### 15. frontend/src/utils/api.js
**Location:** `/app/frontend/src/utils/api.js`

---

## Frontend Components

### 16. frontend/src/components/Layout.js
**Location:** `/app/frontend/src/components/Layout.js`

### 17. frontend/src/components/ui/
*Copy all UI components from shadcn that are already in* `/app/frontend/src/components/ui/`

Key components needed:
- button.jsx
- input.jsx
- label.jsx
- dialog.jsx
- sonner.jsx
- And others as needed

---

## Frontend Pages

### 18. frontend/src/pages/Login.js
**Location:** `/app/frontend/src/pages/Login.js`

### 19. frontend/src/pages/Dashboard.js
**Location:** `/app/frontend/src/pages/Dashboard.js`

### 20. frontend/src/pages/POS.js
**Location:** `/app/frontend/src/pages/POS.js`

### 21. frontend/src/pages/Inventory.js
**Location:** `/app/frontend/src/pages/Inventory.js`

### 22. frontend/src/pages/Customers.js
**Location:** `/app/frontend/src/pages/Customers.js`

### 23. frontend/src/pages/Reports.js
**Location:** `/app/frontend/src/pages/Reports.js`

### 24. frontend/src/pages/Users.js
**Location:** `/app/frontend/src/pages/Users.js`

### 25. frontend/src/pages/Invoice.js
**Location:** `/app/frontend/src/pages/Invoice.js`

---

## Documentation

### 26. README_POSTGRESQL.md
**Location:** `/app/README_POSTGRESQL.md`
*Complete setup instructions for PostgreSQL version*

---

## Quick Start After Copying Files

### 1. Setup PostgreSQL
```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Create database
sudo -u postgres psql -c "CREATE DATABASE freshflow_db;"
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'postgres';"
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### 3. Seed Database
```bash
curl -X POST http://localhost:8001/api/seed
```

### 4. Frontend Setup
```bash
cd frontend
yarn install
yarn start
```

### 5. Login
Open http://localhost:3000
- Admin: admin@freshflow.com / admin123
- Cashier: cashier@freshflow.com / cashier123

---

## Files Summary

**Backend (3 files):**
- server.py (main application)
- requirements.txt (dependencies)
- .env (configuration)

**Frontend (25+ files):**
- Configuration files (5)
- Source files (8)
- Page components (8)
- UI components (multiple)

**Total: ~30-40 files to copy**

---

## Alternative: View Files in This Session

You can use these commands to view any file:
- View a file: Tell me which file you want to see
- I'll show you the complete content
- Copy and paste to your local machine

Example: "Show me the server.py file" or "Show me Login.js"

---

## Need Help?

1. Tell me which file you want to see
2. I'll display the complete content
3. You copy-paste it to your local machine
4. Repeat for all files

Let me know which files you'd like to see first!
