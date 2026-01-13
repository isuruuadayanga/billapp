import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../utils/api';
import { Printer, ArrowLeft } from 'lucide-react';

const Invoice = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [transaction, setTransaction] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTransaction();
  }, [id]);

  const fetchTransaction = async () => {
    try {
      const response = await api.get(`/transactions/${id}`);
      setTransaction(response.data);
    } catch (error) {
      console.error('Failed to fetch transaction:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePrint = () => {
    window.print();
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="w-16 h-16 border-4 border-sage-800 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  if (!transaction) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <p className="text-stone-600 mb-4">Transaction not found</p>
          <button
            onClick={() => navigate('/dashboard')}
            className="bg-sage-800 text-white px-6 py-2 rounded-full"
          >
            Go to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-stone-50 p-8" data-testid="invoice-page">
      {/* Action Buttons */}
      <div className="max-w-4xl mx-auto mb-6 flex items-center justify-between no-print">
        <button
          onClick={() => navigate('/dashboard')}
          className="flex items-center gap-2 text-stone-600 hover:text-stone-900 transition-colors"
        >
          <ArrowLeft size={20} />
          Back to Dashboard
        </button>
        <button
          onClick={handlePrint}
          data-testid="print-invoice-button"
          className="bg-sage-800 text-white px-6 py-3 rounded-full font-medium hover:bg-sage-900 transition-all active:scale-95 flex items-center gap-2 shadow-lg shadow-sage-900/20"
        >
          <Printer size={20} />
          Print Invoice
        </button>
      </div>

      {/* Invoice */}
      <div className="max-w-4xl mx-auto bg-white rounded-2xl shadow-lg border border-stone-200 p-12">
        {/* Header */}
        <div className="flex items-start justify-between mb-12 pb-8 border-b border-stone-200">
          <div>
            <h1 className="text-4xl font-bold text-sage-900 mb-2" style={{ fontFamily: 'Outfit, sans-serif' }}>
              FreshFlow POS
            </h1>
            <p className="text-stone-600">Bakery & Groceries</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-stone-600 uppercase tracking-wider mb-1">Invoice</p>
            <p className="text-xl font-bold text-stone-900 font-mono">#{transaction.id.slice(0, 8)}</p>
            <p className="text-sm text-stone-500 mt-2">
              {new Date(transaction.created_at).toLocaleString()}
            </p>
          </div>
        </div>

        {/* Details */}
        <div className="grid grid-cols-2 gap-8 mb-8">
          <div>
            <p className="text-xs uppercase tracking-wider text-stone-500 mb-2">Cashier</p>
            <p className="text-stone-900 font-semibold">{transaction.cashier_name}</p>
          </div>
          <div>
            <p className="text-xs uppercase tracking-wider text-stone-500 mb-2">Customer</p>
            <p className="text-stone-900 font-semibold">{transaction.customer_name || 'Walk-in Customer'}</p>
          </div>
        </div>

        {/* Items Table */}
        <div className="mb-8">
          <table className="w-full">
            <thead>
              <tr className="border-b-2 border-stone-200">
                <th className="text-left py-3 text-xs uppercase tracking-wider text-stone-600 font-medium">Item</th>
                <th className="text-center py-3 text-xs uppercase tracking-wider text-stone-600 font-medium">Quantity</th>
                <th className="text-right py-3 text-xs uppercase tracking-wider text-stone-600 font-medium">Price</th>
                <th className="text-right py-3 text-xs uppercase tracking-wider text-stone-600 font-medium">Total</th>
              </tr>
            </thead>
            <tbody>
              {transaction.items.map((item, index) => (
                <tr key={index} className="border-b border-stone-100">
                  <td className="py-4 text-stone-900">{item.product_name}</td>
                  <td className="py-4 text-center text-stone-600">{item.quantity}</td>
                  <td className="py-4 text-right text-stone-600">₹{item.unit_price.toFixed(2)}</td>
                  <td className="py-4 text-right font-semibold text-stone-900">₹{item.total.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Totals */}
        <div className="flex justify-end">
          <div className="w-80 space-y-3">
            <div className="flex justify-between text-stone-600">
              <span>Subtotal</span>
              <span className="font-medium">₹{transaction.subtotal.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-stone-600">
              <span>Tax (5%)</span>
              <span className="font-medium">₹{transaction.tax.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-xl font-bold text-stone-900 pt-3 border-t-2 border-stone-200">
              <span>Total</span>
              <span>₹{transaction.total.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-stone-600 pt-3 border-t border-stone-100">
              <span>Cash Received</span>
              <span className="font-medium">₹{transaction.cash_received.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-green-700 font-semibold">
              <span>Change</span>
              <span>₹{transaction.change.toFixed(2)}</span>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="mt-12 pt-8 border-t border-stone-200 text-center">
          <p className="text-stone-600">Thank you for your business!</p>
          <p className="text-sm text-stone-500 mt-2">FreshFlow POS - Bakery & Groceries</p>
        </div>
      </div>
    </div>
  );
};

export default Invoice;
