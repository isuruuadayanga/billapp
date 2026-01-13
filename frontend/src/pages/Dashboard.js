import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import { TrendingUp, TrendingDown, Package, Users, ShoppingCart, AlertTriangle } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const Dashboard = () => {
  const [summary, setSummary] = useState(null);
  const [recentTransactions, setRecentTransactions] = useState([]);
  const [lowStockProducts, setLowStockProducts] = useState([]);
  const [revenueData, setRevenueData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [summaryRes, transactionsRes, lowStockRes, revenueRes] = await Promise.all([
        api.get('/analytics/summary'),
        api.get('/transactions'),
        api.get('/products/low-stock/alerts'),
        api.get('/analytics/revenue?days=7'),
      ]);

      setSummary(summaryRes.data);
      setRecentTransactions(transactionsRes.data.slice(0, 5));
      setLowStockProducts(lowStockRes.data);
      setRevenueData(revenueRes.data);
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="w-16 h-16 border-4 border-sage-800 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="p-8" data-testid="dashboard-page">
      <h1 className="text-4xl font-bold text-stone-900 mb-8" style={{ fontFamily: 'Outfit, sans-serif' }}>
        Dashboard
      </h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm hover:shadow-md transition-shadow" data-testid="today-sales-card">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-stone-600 uppercase tracking-wider font-medium">Today's Sales</p>
            <TrendingUp className="text-green-600" size={20} />
          </div>
          <p className="text-3xl font-bold text-stone-900">₹{summary?.today?.sales?.toFixed(2) || '0.00'}</p>
          <p className="text-sm text-stone-500 mt-1">{summary?.today?.transactions || 0} transactions</p>
        </div>

        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm hover:shadow-md transition-shadow">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-stone-600 uppercase tracking-wider font-medium">Weekly Sales</p>
            <ShoppingCart className="text-sage-700" size={20} />
          </div>
          <p className="text-3xl font-bold text-stone-900">₹{summary?.week?.sales?.toFixed(2) || '0.00'}</p>
          <p className="text-sm text-stone-500 mt-1">{summary?.week?.transactions || 0} transactions</p>
        </div>

        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm hover:shadow-md transition-shadow">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-stone-600 uppercase tracking-wider font-medium">Total Products</p>
            <Package className="text-orange-700" size={20} />
          </div>
          <p className="text-3xl font-bold text-stone-900">{summary?.total_products || 0}</p>
          <p className="text-sm text-stone-500 mt-1">{lowStockProducts.length} low stock</p>
        </div>

        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm hover:shadow-md transition-shadow">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-stone-600 uppercase tracking-wider font-medium">Total Customers</p>
            <Users className="text-blue-600" size={20} />
          </div>
          <p className="text-3xl font-bold text-stone-900">{summary?.total_customers || 0}</p>
        </div>
      </div>

      {/* Charts and Lists */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Revenue Chart */}
        <div className="lg:col-span-2 bg-white p-6 rounded-xl border border-stone-200 shadow-sm">
          <h2 className="text-xl font-semibold text-stone-900 mb-4" style={{ fontFamily: 'Outfit, sans-serif' }}>
            Revenue Trend (Last 7 Days)
          </h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={revenueData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e7e5e4" />
                <XAxis dataKey="date" stroke="#78716c" style={{ fontSize: '12px' }} />
                <YAxis stroke="#78716c" style={{ fontSize: '12px' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'white',
                    border: '1px solid #e7e5e4',
                    borderRadius: '8px',
                  }}
                />
                <Line type="monotone" dataKey="revenue" stroke="#3f6212" strokeWidth={2} dot={{ fill: '#3f6212' }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Low Stock Alerts */}
        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm" data-testid="low-stock-alerts">
          <div className="flex items-center gap-2 mb-4">
            <AlertTriangle className="text-orange-600" size={20} />
            <h2 className="text-xl font-semibold text-stone-900" style={{ fontFamily: 'Outfit, sans-serif' }}>
              Low Stock Alerts
            </h2>
          </div>
          <div className="space-y-3 max-h-64 overflow-y-auto">
            {lowStockProducts.length === 0 ? (
              <p className="text-stone-500 text-sm">No low stock items</p>
            ) : (
              lowStockProducts.map((product) => (
                <div key={product.id} className="flex items-center justify-between p-3 bg-orange-50 rounded-lg border border-orange-100">
                  <div>
                    <p className="font-medium text-stone-900">{product.name}</p>
                    <p className="text-xs text-stone-600">{product.category}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-bold text-orange-700">{product.stock} {product.unit}</p>
                    <p className="text-xs text-stone-500">Low</p>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Recent Transactions */}
      <div className="mt-6 bg-white p-6 rounded-xl border border-stone-200 shadow-sm" data-testid="recent-transactions">
        <h2 className="text-xl font-semibold text-stone-900 mb-4" style={{ fontFamily: 'Outfit, sans-serif' }}>
          Recent Transactions
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-stone-200">
                <th className="text-left py-3 px-4 text-xs uppercase tracking-wider text-stone-600 font-medium">Invoice ID</th>
                <th className="text-left py-3 px-4 text-xs uppercase tracking-wider text-stone-600 font-medium">Date</th>
                <th className="text-left py-3 px-4 text-xs uppercase tracking-wider text-stone-600 font-medium">Customer</th>
                <th className="text-left py-3 px-4 text-xs uppercase tracking-wider text-stone-600 font-medium">Items</th>
                <th className="text-right py-3 px-4 text-xs uppercase tracking-wider text-stone-600 font-medium">Total</th>
              </tr>
            </thead>
            <tbody>
              {recentTransactions.length === 0 ? (
                <tr>
                  <td colSpan="5" className="text-center py-8 text-stone-500">
                    No transactions yet
                  </td>
                </tr>
              ) : (
                recentTransactions.map((transaction) => (
                  <tr key={transaction.id} className="border-b border-stone-100 hover:bg-stone-50">
                    <td className="py-3 px-4">
                      <span className="font-mono text-sm text-stone-900">{transaction.id.slice(0, 8)}</span>
                    </td>
                    <td className="py-3 px-4 text-sm text-stone-600">
                      {new Date(transaction.created_at).toLocaleDateString()}
                    </td>
                    <td className="py-3 px-4 text-sm text-stone-600">
                      {transaction.customer_name || 'Walk-in'}
                    </td>
                    <td className="py-3 px-4 text-sm text-stone-600">
                      {transaction.items.length} item(s)
                    </td>
                    <td className="py-3 px-4 text-right font-semibold text-stone-900">
                      ₹{transaction.total.toFixed(2)}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
