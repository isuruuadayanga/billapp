import requests
import sys
import json
from datetime import datetime

class BakeryBillingAPITester:
    def __init__(self, base_url="https://bakery-billing-5.preview.emergentagent.com"):
        self.base_url = base_url
        self.admin_token = None
        self.cashier_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, token=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return True, response.json() if response.text else {}
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                self.failed_tests.append(f"{name}: Expected {expected_status}, got {response.status_code}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append(f"{name}: {str(e)}")
            return False, {}

    def test_seed_database(self):
        """Seed the database with initial data"""
        print("\n🌱 Seeding database...")
        success, response = self.run_test("Seed Database", "POST", "seed", 200)
        return success

    def test_admin_login(self):
        """Test admin login"""
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data={"email": "admin@freshflow.com", "password": "admin123"}
        )
        if success and 'access_token' in response:
            self.admin_token = response['access_token']
            print(f"   Admin token obtained: {self.admin_token[:20]}...")
            return True
        return False

    def test_cashier_login(self):
        """Test cashier login"""
        success, response = self.run_test(
            "Cashier Login",
            "POST",
            "auth/login",
            200,
            data={"email": "cashier@freshflow.com", "password": "cashier123"}
        )
        if success and 'access_token' in response:
            self.cashier_token = response['access_token']
            print(f"   Cashier token obtained: {self.cashier_token[:20]}...")
            return True
        return False

    def test_get_current_user(self):
        """Test getting current user info"""
        success, response = self.run_test(
            "Get Current User (Admin)",
            "GET",
            "auth/me",
            200,
            token=self.admin_token
        )
        return success

    def test_get_products(self):
        """Test getting products"""
        success, response = self.run_test(
            "Get Products",
            "GET",
            "products",
            200,
            token=self.admin_token
        )
        if success:
            print(f"   Found {len(response)} products")
        return success

    def test_create_product(self):
        """Test creating a new product"""
        product_data = {
            "name": "Test Bread",
            "category": "Bakery",
            "price": 25.0,
            "stock": 100,
            "unit": "pcs",
            "low_stock_threshold": 10
        }
        success, response = self.run_test(
            "Create Product",
            "POST",
            "products",
            200,
            data=product_data,
            token=self.admin_token
        )
        if success:
            self.test_product_id = response.get('id')
            print(f"   Created product with ID: {self.test_product_id}")
        return success

    def test_update_product(self):
        """Test updating a product"""
        if not hasattr(self, 'test_product_id'):
            print("   Skipping - No test product ID available")
            return False
        
        update_data = {
            "price": 30.0,
            "stock": 80
        }
        success, response = self.run_test(
            "Update Product",
            "PUT",
            f"products/{self.test_product_id}",
            200,
            data=update_data,
            token=self.admin_token
        )
        return success

    def test_get_low_stock_alerts(self):
        """Test getting low stock alerts"""
        success, response = self.run_test(
            "Get Low Stock Alerts",
            "GET",
            "products/low-stock/alerts",
            200,
            token=self.admin_token
        )
        if success:
            print(f"   Found {len(response)} low stock items")
        return success

    def test_get_customers(self):
        """Test getting customers"""
        success, response = self.run_test(
            "Get Customers",
            "GET",
            "customers",
            200,
            token=self.cashier_token
        )
        return success

    def test_create_customer(self):
        """Test creating a customer"""
        customer_data = {
            "name": "Test Customer",
            "phone": "9876543210",
            "email": "test@example.com",
            "address": "Test Address"
        }
        success, response = self.run_test(
            "Create Customer",
            "POST",
            "customers",
            200,
            data=customer_data,
            token=self.cashier_token
        )
        if success:
            self.test_customer_id = response.get('id')
            print(f"   Created customer with ID: {self.test_customer_id}")
        return success

    def test_create_transaction(self):
        """Test creating a transaction"""
        transaction_data = {
            "items": [
                {
                    "product_id": "test-product-id",
                    "product_name": "Test Bread",
                    "quantity": 2,
                    "unit_price": 25.0,
                    "total": 50.0
                }
            ],
            "subtotal": 50.0,
            "tax": 2.5,
            "total": 52.5,
            "cash_received": 60.0,
            "change": 7.5
        }
        
        # First get a real product ID
        success, products = self.run_test("Get Products for Transaction", "GET", "products", 200, token=self.cashier_token)
        if success and products:
            product = products[0]
            transaction_data["items"][0]["product_id"] = product["id"]
            transaction_data["items"][0]["product_name"] = product["name"]
            transaction_data["items"][0]["unit_price"] = product["price"]
            transaction_data["items"][0]["total"] = product["price"] * 2
            transaction_data["subtotal"] = product["price"] * 2
            transaction_data["tax"] = transaction_data["subtotal"] * 0.05
            transaction_data["total"] = transaction_data["subtotal"] + transaction_data["tax"]
            transaction_data["cash_received"] = transaction_data["total"] + 10
            transaction_data["change"] = transaction_data["cash_received"] - transaction_data["total"]
        
        success, response = self.run_test(
            "Create Transaction",
            "POST",
            "transactions",
            200,
            data=transaction_data,
            token=self.cashier_token
        )
        if success:
            self.test_transaction_id = response.get('id')
            print(f"   Created transaction with ID: {self.test_transaction_id}")
        return success

    def test_get_transactions(self):
        """Test getting transactions"""
        success, response = self.run_test(
            "Get Transactions",
            "GET",
            "transactions",
            200,
            token=self.admin_token
        )
        if success:
            print(f"   Found {len(response)} transactions")
        return success

    def test_get_transaction_by_id(self):
        """Test getting a specific transaction"""
        if not hasattr(self, 'test_transaction_id'):
            print("   Skipping - No test transaction ID available")
            return False
        
        success, response = self.run_test(
            "Get Transaction by ID",
            "GET",
            f"transactions/{self.test_transaction_id}",
            200,
            token=self.admin_token
        )
        return success

    def test_analytics_summary(self):
        """Test analytics summary"""
        success, response = self.run_test(
            "Analytics Summary",
            "GET",
            "analytics/summary",
            200,
            token=self.admin_token
        )
        if success:
            print(f"   Today's sales: ₹{response.get('today', {}).get('sales', 0)}")
        return success

    def test_top_products(self):
        """Test top products analytics"""
        success, response = self.run_test(
            "Top Products Analytics",
            "GET",
            "analytics/top-products",
            200,
            token=self.admin_token
        )
        if success:
            print(f"   Found {len(response)} top products")
        return success

    def test_revenue_chart(self):
        """Test revenue chart data"""
        success, response = self.run_test(
            "Revenue Chart Data",
            "GET",
            "analytics/revenue?days=7",
            200,
            token=self.admin_token
        )
        if success:
            print(f"   Got {len(response)} days of revenue data")
        return success

    def test_get_users(self):
        """Test getting users (admin only)"""
        success, response = self.run_test(
            "Get Users (Admin)",
            "GET",
            "users",
            200,
            token=self.admin_token
        )
        if success:
            print(f"   Found {len(response)} users")
        return success

    def test_create_user(self):
        """Test creating a new user"""
        user_data = {
            "email": "testuser@example.com",
            "password": "testpass123",
            "name": "Test User",
            "role": "cashier"
        }
        success, response = self.run_test(
            "Create User",
            "POST",
            "auth/register",
            200,
            data=user_data,
            token=self.admin_token
        )
        if success:
            self.test_user_id = response.get('id')
            print(f"   Created user with ID: {self.test_user_id}")
        return success

    def test_role_based_access(self):
        """Test role-based access control"""
        # Cashier should not be able to access admin endpoints
        success, response = self.run_test(
            "Cashier Access to Users (Should Fail)",
            "GET",
            "users",
            403,  # Expecting forbidden
            token=self.cashier_token
        )
        return success

    def test_delete_user(self):
        """Test deleting a user"""
        if not hasattr(self, 'test_user_id'):
            print("   Skipping - No test user ID available")
            return False
        
        success, response = self.run_test(
            "Delete User",
            "DELETE",
            f"users/{self.test_user_id}",
            200,
            token=self.admin_token
        )
        return success

    def test_delete_product(self):
        """Test deleting a product"""
        if not hasattr(self, 'test_product_id'):
            print("   Skipping - No test product ID available")
            return False
        
        success, response = self.run_test(
            "Delete Product",
            "DELETE",
            f"products/{self.test_product_id}",
            200,
            token=self.admin_token
        )
        return success

def main():
    print("🚀 Starting Bakery Billing System API Tests")
    print("=" * 50)
    
    tester = BakeryBillingAPITester()
    
    # Test sequence
    test_sequence = [
        tester.test_seed_database,
        tester.test_admin_login,
        tester.test_cashier_login,
        tester.test_get_current_user,
        tester.test_get_products,
        tester.test_create_product,
        tester.test_update_product,
        tester.test_get_low_stock_alerts,
        tester.test_get_customers,
        tester.test_create_customer,
        tester.test_create_transaction,
        tester.test_get_transactions,
        tester.test_get_transaction_by_id,
        tester.test_analytics_summary,
        tester.test_top_products,
        tester.test_revenue_chart,
        tester.test_get_users,
        tester.test_create_user,
        tester.test_role_based_access,
        tester.test_delete_user,
        tester.test_delete_product,
    ]
    
    # Run all tests
    for test_func in test_sequence:
        try:
            test_func()
        except Exception as e:
            print(f"❌ Test {test_func.__name__} crashed: {str(e)}")
            tester.failed_tests.append(f"{test_func.__name__}: {str(e)}")
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.failed_tests:
        print("\n❌ Failed Tests:")
        for failure in tester.failed_tests:
            print(f"   • {failure}")
    
    success_rate = (tester.tests_passed / tester.tests_run * 100) if tester.tests_run > 0 else 0
    print(f"\n✨ Success Rate: {success_rate:.1f}%")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())