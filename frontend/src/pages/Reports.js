import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { TrendingUp, Package, DollarSign } from 'lucide-react';

const Reports = () => {
  const [summary, setSummary] = useState(null);
  const [topProducts, setTopProducts] = useState([]);
  const [revenueData, setRevenueData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchReportsData();
  }, []);

  const fetchReportsData = async () => {
    try {
      const [summaryRes, topProductsRes, revenueRes] = await Promise.all([
        api.get('/analytics/summary'),
        api.get('/analytics/top-products'),
        api.get('/analytics/revenue?days=30'),
      ]);

      setSummary(summaryRes.data);
      setTopProducts(topProductsRes.data);
      setRevenueData(revenueRes.data);
    } catch (error) {
      console.error('Failed to fetch reports:', error);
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
    <div className="p-8" data-testid="reports-page">
      <h1 className="text-4xl font-bold text-stone-900 mb-8" style={{ fontFamily: 'Outfit, sans-serif' }}>
        Sales Reports & Analytics
      </h1>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-stone-600 uppercase tracking-wider font-medium">Monthly Revenue</p>
            <DollarSign className="text-green-600" size={24} />
          </div>
          <p className="text-3xl font-bold text-stone-900">₹{summary?.month?.sales?.toFixed(2) || '0.00'}</p>
          <p className="text-sm text-stone-500 mt-1">{summary?.month?.transactions || 0} transactions</p>
        </div>

        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-stone-600 uppercase tracking-wider font-medium">Weekly Revenue</p>
            <TrendingUp className="text-sage-700" size={24} />
          </div>
          <p className="text-3xl font-bold text-stone-900">₹{summary?.week?.sales?.toFixed(2) || '0.00'}</p>
          <p className="text-sm text-stone-500 mt-1">{summary?.week?.transactions || 0} transactions</p>
        </div>

        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-stone-600 uppercase tracking-wider font-medium">Total Products</p>
            <Package className="text-orange-700" size={24} />
          </div>
          <p className="text-3xl font-bold text-stone-900">{summary?.total_products || 0}</p>
          <p className="text-sm text-stone-500 mt-1">In inventory</p>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Revenue Chart */}
        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm">
          <h2 className="text-xl font-semibold text-stone-900 mb-4" style={{ fontFamily: 'Outfit, sans-serif' }}>
            Revenue Trend (30 Days)
          </h2>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={revenueData}>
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
                <Bar dataKey="revenue" fill="#3f6212" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Top Products */}
        <div className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm">
          <h2 className="text-xl font-semibold text-stone-900 mb-4" style={{ fontFamily: 'Outfit, sans-serif' }}>
            Top Selling Products
          </h2>
          <div className="space-y-3">
            {topProducts.map((product, index) => (
              <div key={product.product_id} className="flex items-center gap-4 p-4 bg-stone-50 rounded-lg">
                <div className="w-10 h-10 rounded-full bg-sage-100 flex items-center justify-center font-bold text-sage-800">
                  {index + 1}
                </div>
                <div className="flex-1">
                  <p className="font-semibold text-stone-900">{product.product_name}</p>
                  <p className="text-sm text-stone-600">{product.quantity_sold} units sold</p>
                </div>
                <div className="text-right">
                  <p className="font-bold text-sage-800">₹{product.revenue.toFixed(2)}</p>
                  <p className="text-xs text-stone-500">Revenue</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Reports;
