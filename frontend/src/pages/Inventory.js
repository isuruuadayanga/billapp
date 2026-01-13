import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import { toast } from 'sonner';
import { Plus, Edit, Trash2, Package, Search } from 'lucide-react';

const Inventory = () => {
  const [products, setProducts] = useState([]);
  const [filteredProducts, setFilteredProducts] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [editingProduct, setEditingProduct] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    category: '',
    price: '',
    stock: '',
    unit: 'pcs',
    low_stock_threshold: '10',
    image_url: '',
  });

  useEffect(() => {
    fetchProducts();
  }, []);

  useEffect(() => {
    const filtered = products.filter(p =>
      p.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      p.category.toLowerCase().includes(searchQuery.toLowerCase())
    );
    setFilteredProducts(filtered);
  }, [searchQuery, products]);

  const fetchProducts = async () => {
    try {
      const response = await api.get('/products');
      setProducts(response.data);
    } catch (error) {
      toast.error('Failed to fetch products');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      if (editingProduct) {
        await api.put(`/products/${editingProduct.id}`, {
          ...formData,
          price: parseFloat(formData.price),
          stock: parseInt(formData.stock),
          low_stock_threshold: parseInt(formData.low_stock_threshold),
        });
        toast.success('Product updated successfully');
      } else {
        await api.post('/products', {
          ...formData,
          price: parseFloat(formData.price),
          stock: parseInt(formData.stock),
          low_stock_threshold: parseInt(formData.low_stock_threshold),
        });
        toast.success('Product added successfully');
      }
      fetchProducts();
      closeModal();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Operation failed');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this product?')) return;

    try {
      await api.delete(`/products/${id}`);
      toast.success('Product deleted successfully');
      fetchProducts();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Delete failed');
    }
  };

  const openModal = (product = null) => {
    if (product) {
      setEditingProduct(product);
      setFormData({
        name: product.name,
        category: product.category,
        price: product.price.toString(),
        stock: product.stock.toString(),
        unit: product.unit,
        low_stock_threshold: product.low_stock_threshold.toString(),
        image_url: product.image_url || '',
      });
    } else {
      setEditingProduct(null);
      setFormData({
        name: '',
        category: '',
        price: '',
        stock: '',
        unit: 'pcs',
        low_stock_threshold: '10',
        image_url: '',
      });
    }
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setEditingProduct(null);
  };

  return (
    <div className="p-8" data-testid="inventory-page">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-4xl font-bold text-stone-900" style={{ fontFamily: 'Outfit, sans-serif' }}>
          Inventory Management
        </h1>
        <button
          onClick={() => openModal()}
          data-testid="add-product-button"
          className="bg-sage-800 text-white px-6 py-3 rounded-full font-medium hover:bg-sage-900 transition-all active:scale-95 flex items-center gap-2 shadow-lg shadow-sage-900/20"
        >
          <Plus size={20} />
          Add Product
        </button>
      </div>

      {/* Search */}
      <div className="mb-6">
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-stone-400" size={20} />
          <input
            type="text"
            data-testid="inventory-search-input"
            placeholder="Search products..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-3 bg-white border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600 focus:border-transparent transition-all"
          />
        </div>
      </div>

      {/* Products Table */}
      <div className="bg-white rounded-xl border border-stone-200 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-stone-50 border-b border-stone-200">
              <tr>
                <th className="text-left py-4 px-6 text-xs uppercase tracking-wider text-stone-600 font-medium">Product</th>
                <th className="text-left py-4 px-6 text-xs uppercase tracking-wider text-stone-600 font-medium">Category</th>
                <th className="text-right py-4 px-6 text-xs uppercase tracking-wider text-stone-600 font-medium">Price</th>
                <th className="text-right py-4 px-6 text-xs uppercase tracking-wider text-stone-600 font-medium">Stock</th>
                <th className="text-center py-4 px-6 text-xs uppercase tracking-wider text-stone-600 font-medium">Status</th>
                <th className="text-right py-4 px-6 text-xs uppercase tracking-wider text-stone-600 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredProducts.map((product) => (
                <tr key={product.id} className="border-b border-stone-100 hover:bg-stone-50" data-testid={`product-row-${product.id}`}>
                  <td className="py-4 px-6">
                    <div className="flex items-center gap-3">
                      {product.image_url ? (
                        <img src={product.image_url} alt={product.name} className="w-12 h-12 rounded-lg object-cover" />
                      ) : (
                        <div className="w-12 h-12 rounded-lg bg-stone-100 flex items-center justify-center">
                          <Package className="text-stone-400" size={24} />
                        </div>
                      )}
                      <span className="font-semibold text-stone-900">{product.name}</span>
                    </div>
                  </td>
                  <td className="py-4 px-6 text-stone-600">{product.category}</td>
                  <td className="py-4 px-6 text-right font-semibold text-stone-900">₹{product.price}</td>
                  <td className="py-4 px-6 text-right text-stone-600">{product.stock} {product.unit}</td>
                  <td className="py-4 px-6 text-center">
                    {product.stock <= product.low_stock_threshold ? (
                      <span className="inline-block px-3 py-1 text-xs font-medium bg-orange-100 text-orange-700 rounded-full">
                        Low Stock
                      </span>
                    ) : (
                      <span className="inline-block px-3 py-1 text-xs font-medium bg-green-100 text-green-700 rounded-full">
                        In Stock
                      </span>
                    )}
                  </td>
                  <td className="py-4 px-6">
                    <div className="flex items-center justify-end gap-2">
                      <button
                        onClick={() => openModal(product)}
                        data-testid={`edit-product-${product.id}`}
                        className="p-2 text-sage-700 hover:bg-sage-50 rounded-lg transition-colors"
                      >
                        <Edit size={18} />
                      </button>
                      <button
                        onClick={() => handleDelete(product.id)}
                        data-testid={`delete-product-${product.id}`}
                        className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                      >
                        <Trash2 size={18} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add/Edit Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full p-6" data-testid="product-modal">
            <h2 className="text-2xl font-bold text-stone-900 mb-6" style={{ fontFamily: 'Outfit, sans-serif' }}>
              {editingProduct ? 'Edit Product' : 'Add New Product'}
            </h2>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-stone-700 mb-2">Product Name</label>
                  <input
                    type="text"
                    data-testid="product-name-input"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                    className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-stone-700 mb-2">Category</label>
                  <input
                    type="text"
                    data-testid="product-category-input"
                    value={formData.category}
                    onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                    required
                    className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                  />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div>
                  <label className="block text-sm font-medium text-stone-700 mb-2">Price (₹)</label>
                  <input
                    type="number"
                    data-testid="product-price-input"
                    step="0.01"
                    value={formData.price}
                    onChange={(e) => setFormData({ ...formData, price: e.target.value })}
                    required
                    className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-stone-700 mb-2">Stock</label>
                  <input
                    type="number"
                    data-testid="product-stock-input"
                    value={formData.stock}
                    onChange={(e) => setFormData({ ...formData, stock: e.target.value })}
                    required
                    className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-stone-700 mb-2">Unit</label>
                  <select
                    data-testid="product-unit-select"
                    value={formData.unit}
                    onChange={(e) => setFormData({ ...formData, unit: e.target.value })}
                    className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                  >
                    <option value="pcs">pcs</option>
                    <option value="kg">kg</option>
                    <option value="ltr">ltr</option>
                    <option value="dozen">dozen</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Low Stock Threshold</label>
                <input
                  type="number"
                  value={formData.low_stock_threshold}
                  onChange={(e) => setFormData({ ...formData, low_stock_threshold: e.target.value })}
                  required
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Image URL (optional)</label>
                <input
                  type="url"
                  value={formData.image_url}
                  onChange={(e) => setFormData({ ...formData, image_url: e.target.value })}
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                  placeholder="https://..."
                />
              </div>

              <div className="flex gap-3 pt-4">
                <button
                  type="button"
                  onClick={closeModal}
                  className="flex-1 bg-white text-stone-900 border border-stone-200 py-3 rounded-full font-medium hover:bg-stone-50 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  data-testid="save-product-button"
                  className="flex-1 bg-sage-800 text-white py-3 rounded-full font-medium hover:bg-sage-900 transition-all active:scale-95 shadow-lg shadow-sage-900/20"
                >
                  {editingProduct ? 'Update' : 'Add'} Product
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Inventory;
