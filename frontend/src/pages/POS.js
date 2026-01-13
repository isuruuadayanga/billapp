import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import { toast } from 'sonner';
import { Search, Plus, Minus, Trash2, ShoppingBag, X } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const POS = () => {
  const [products, setProducts] = useState([]);
  const [filteredProducts, setFilteredProducts] = useState([]);
  const [cart, setCart] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [showCheckoutModal, setShowCheckoutModal] = useState(false);
  const [cashReceived, setCashReceived] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    fetchProducts();
  }, []);

  useEffect(() => {
    filterProducts();
  }, [searchQuery, selectedCategory, products]);

  const fetchProducts = async () => {
    try {
      const response = await api.get('/products');
      setProducts(response.data);
      const uniqueCategories = ['All', ...new Set(response.data.map(p => p.category))];
      setCategories(uniqueCategories);
    } catch (error) {
      toast.error('Failed to fetch products');
    }
  };

  const filterProducts = () => {
    let filtered = products;

    if (selectedCategory !== 'All') {
      filtered = filtered.filter(p => p.category === selectedCategory);
    }

    if (searchQuery) {
      filtered = filtered.filter(p =>
        p.name.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    setFilteredProducts(filtered);
  };

  const addToCart = (product) => {
    const existingItem = cart.find(item => item.id === product.id);

    if (existingItem) {
      if (existingItem.quantity >= product.stock) {
        toast.error('Insufficient stock');
        return;
      }
      setCart(cart.map(item =>
        item.id === product.id
          ? { ...item, quantity: item.quantity + 1 }
          : item
      ));
    } else {
      if (product.stock === 0) {
        toast.error('Product out of stock');
        return;
      }
      setCart([...cart, { ...product, quantity: 1 }]);
    }
  };

  const updateQuantity = (productId, change) => {
    const product = products.find(p => p.id === productId);
    const cartItem = cart.find(item => item.id === productId);

    if (change > 0 && cartItem.quantity >= product.stock) {
      toast.error('Insufficient stock');
      return;
    }

    setCart(cart.map(item =>
      item.id === productId
        ? { ...item, quantity: Math.max(1, item.quantity + change) }
        : item
    ).filter(item => item.quantity > 0));
  };

  const removeFromCart = (productId) => {
    setCart(cart.filter(item => item.id !== productId));
  };

  const calculateTotal = () => {
    const subtotal = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
    const tax = subtotal * 0.05; // 5% tax
    const total = subtotal + tax;
    return { subtotal, tax, total };
  };

  const handleCheckout = async () => {
    if (cart.length === 0) {
      toast.error('Cart is empty');
      return;
    }

    setShowCheckoutModal(true);
  };

  const confirmCheckout = async () => {
    const { subtotal, tax, total } = calculateTotal();
    const cash = parseFloat(cashReceived);

    if (!cash || cash < total) {
      toast.error('Insufficient cash received');
      return;
    }

    const change = cash - total;

    setLoading(true);

    try {
      const transactionData = {
        items: cart.map(item => ({
          product_id: item.id,
          product_name: item.name,
          quantity: item.quantity,
          unit_price: item.price,
          total: item.price * item.quantity,
        })),
        subtotal,
        tax,
        total,
        cash_received: cash,
        change,
      };

      const response = await api.post('/transactions', transactionData);
      toast.success('Transaction completed successfully!');
      
      // Clear cart and reset
      setCart([]);
      setCashReceived('');
      setShowCheckoutModal(false);
      
      // Navigate to invoice
      navigate(`/invoice/${response.data.id}`);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Transaction failed');
    } finally {
      setLoading(false);
    }
  };

  const { subtotal, tax, total } = calculateTotal();

  return (
    <div className="h-screen flex" data-testid="pos-page">
      {/* Left Panel - Products */}
      <div className="flex-1 flex flex-col bg-stone-50">
        {/* Header */}
        <div className="bg-white/80 backdrop-blur-xl border-b border-stone-200/50 sticky top-0 z-10 p-6">
          <h1 className="text-3xl font-bold text-stone-900 mb-4" style={{ fontFamily: 'Outfit, sans-serif' }}>
            Point of Sale
          </h1>

          {/* Search */}
          <div className="relative mb-4">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-stone-400" size={20} />
            <input
              type="text"
              data-testid="pos-search-input"
              placeholder="Search products..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-3 bg-stone-50 border-transparent focus:bg-white focus:border-sage-600 rounded-full focus:outline-none focus:ring-2 focus:ring-sage-100 transition-all"
            />
          </div>

          {/* Categories */}
          <div className="flex gap-2 overflow-x-auto pb-2">
            {categories.map(category => (
              <button
                key={category}
                data-testid={`category-${category.toLowerCase()}`}
                onClick={() => setSelectedCategory(category)}
                className={`px-4 py-2 rounded-full font-medium whitespace-nowrap transition-all ${
                  selectedCategory === category
                    ? 'bg-sage-800 text-white shadow-lg shadow-sage-900/20'
                    : 'bg-white text-stone-600 border border-stone-200 hover:bg-stone-50'
                }`}
              >
                {category}
              </button>
            ))}
          </div>
        </div>

        {/* Products Grid */}
        <div className="flex-1 overflow-y-auto p-6">
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {filteredProducts.map(product => (
              <div
                key={product.id}
                data-testid={`product-card-${product.id}`}
                onClick={() => addToCart(product)}
                className="group relative bg-white rounded-2xl border border-stone-100 shadow-sm hover:shadow-lg hover:-translate-y-1 transition-all duration-300 overflow-hidden cursor-pointer"
              >
                <div className="aspect-square w-full bg-stone-100 overflow-hidden">
                  {product.image_url ? (
                    <img
                      src={product.image_url}
                      alt={product.name}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center">
                      <Package className="text-stone-300" size={48} />
                    </div>
                  )}
                </div>
                <div className="p-4">
                  <h3 className="font-semibold text-stone-900 truncate">{product.name}</h3>
                  <p className="text-xs text-stone-500 mb-2">{product.category}</p>
                  <div className="flex items-center justify-between">
                    <p className="text-sage-700 font-bold text-lg">₹{product.price}</p>
                    <p className="text-xs text-stone-500">{product.stock} {product.unit}</p>
                  </div>
                </div>
                <div className="absolute bottom-4 right-4 bg-white text-stone-900 p-2 rounded-full shadow-md opacity-0 group-hover:opacity-100 transition-opacity">
                  <Plus size={20} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right Panel - Cart */}
      <div className="w-96 bg-white border-l border-stone-200 flex flex-col shadow-xl" data-testid="cart-panel">
        <div className="p-6 border-b border-stone-200">
          <h2 className="text-2xl font-bold text-stone-900" style={{ fontFamily: 'Outfit, sans-serif' }}>
            Current Order
          </h2>
        </div>

        {/* Cart Items */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {cart.length === 0 ? (
            <div className="text-center py-12">
              <ShoppingBag className="mx-auto text-stone-300 mb-3" size={48} />
              <p className="text-stone-500">Cart is empty</p>
              <p className="text-stone-400 text-sm mt-1">Add items to start</p>
            </div>
          ) : (
            cart.map(item => (
              <div key={item.id} className="bg-stone-50 rounded-lg p-4" data-testid={`cart-item-${item.id}`}>
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1">
                    <h3 className="font-semibold text-stone-900">{item.name}</h3>
                    <p className="text-sm text-stone-600">₹{item.price} / {item.unit}</p>
                  </div>
                  <button
                    onClick={() => removeFromCart(item.id)}
                    data-testid={`remove-item-${item.id}`}
                    className="text-red-600 hover:text-red-700 p-1"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => updateQuantity(item.id, -1)}
                      data-testid={`decrease-qty-${item.id}`}
                      className="w-8 h-8 rounded-full bg-white border border-stone-200 flex items-center justify-center hover:bg-stone-100 transition-colors"
                    >
                      <Minus size={16} />
                    </button>
                    <span className="w-12 text-center font-semibold">{item.quantity}</span>
                    <button
                      onClick={() => updateQuantity(item.id, 1)}
                      data-testid={`increase-qty-${item.id}`}
                      className="w-8 h-8 rounded-full bg-white border border-stone-200 flex items-center justify-center hover:bg-stone-100 transition-colors"
                    >
                      <Plus size={16} />
                    </button>
                  </div>
                  <p className="font-bold text-stone-900">₹{(item.price * item.quantity).toFixed(2)}</p>
                </div>
              </div>
            ))
          )}
        </div>

        {/* Cart Summary */}
        <div className="border-t border-stone-200 p-6 space-y-4 bg-stone-50">
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-stone-600">Subtotal</span>
              <span className="font-medium">₹{subtotal.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-stone-600">Tax (5%)</span>
              <span className="font-medium">₹{tax.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-lg font-bold border-t border-stone-200 pt-2">
              <span>Total</span>
              <span className="text-sage-800" data-testid="cart-total">₹{total.toFixed(2)}</span>
            </div>
          </div>

          <button
            onClick={handleCheckout}
            data-testid="checkout-button"
            disabled={cart.length === 0}
            className="w-full bg-sage-800 text-white py-3 rounded-full font-medium hover:bg-sage-900 transition-all duration-200 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-sage-900/20"
          >
            Checkout
          </button>
        </div>
      </div>

      {/* Checkout Modal */}
      {showCheckoutModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6" data-testid="checkout-modal">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-stone-900" style={{ fontFamily: 'Outfit, sans-serif' }}>
                Complete Payment
              </h2>
              <button
                onClick={() => setShowCheckoutModal(false)}
                className="text-stone-400 hover:text-stone-600"
              >
                <X size={24} />
              </button>
            </div>

            <div className="space-y-4 mb-6">
              <div className="bg-stone-50 p-4 rounded-lg">
                <p className="text-sm text-stone-600 mb-1">Total Amount</p>
                <p className="text-3xl font-bold text-sage-900">₹{total.toFixed(2)}</p>
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">
                  Cash Received
                </label>
                <input
                  type="number"
                  data-testid="cash-received-input"
                  value={cashReceived}
                  onChange={(e) => setCashReceived(e.target.value)}
                  placeholder="Enter amount"
                  className="w-full px-4 py-3 bg-white border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600 focus:border-transparent transition-all"
                  autoFocus
                />
              </div>

              {cashReceived && parseFloat(cashReceived) >= total && (
                <div className="bg-green-50 p-4 rounded-lg border border-green-200">
                  <p className="text-sm text-green-800 mb-1">Change to Return</p>
                  <p className="text-2xl font-bold text-green-900" data-testid="change-amount">
                    ₹{(parseFloat(cashReceived) - total).toFixed(2)}
                  </p>
                </div>
              )}
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setShowCheckoutModal(false)}
                className="flex-1 bg-white text-stone-900 border border-stone-200 py-3 rounded-full font-medium hover:bg-stone-50 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={confirmCheckout}
                data-testid="confirm-payment-button"
                disabled={loading || !cashReceived || parseFloat(cashReceived) < total}
                className="flex-1 bg-sage-800 text-white py-3 rounded-full font-medium hover:bg-sage-900 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-sage-900/20"
              >
                {loading ? 'Processing...' : 'Confirm Payment'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default POS;
