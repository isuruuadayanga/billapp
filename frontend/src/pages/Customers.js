import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import { toast } from 'sonner';
import { Plus, Search, User } from 'lucide-react';

const Customers = () => {
  const [customers, setCustomers] = useState([]);
  const [filteredCustomers, setFilteredCustomers] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    phone: '',
    email: '',
    address: '',
  });

  useEffect(() => {
    fetchCustomers();
  }, []);

  useEffect(() => {
    const filtered = customers.filter(c =>
      c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      c.phone.includes(searchQuery)
    );
    setFilteredCustomers(filtered);
  }, [searchQuery, customers]);

  const fetchCustomers = async () => {
    try {
      const response = await api.get('/customers');
      setCustomers(response.data);
    } catch (error) {
      toast.error('Failed to fetch customers');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      await api.post('/customers', formData);
      toast.success('Customer added successfully');
      fetchCustomers();
      closeModal();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to add customer');
    }
  };

  const closeModal = () => {
    setShowModal(false);
    setFormData({ name: '', phone: '', email: '', address: '' });
  };

  return (
    <div className="p-8" data-testid="customers-page">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-4xl font-bold text-stone-900" style={{ fontFamily: 'Outfit, sans-serif' }}>
          Customers
        </h1>
        <button
          onClick={() => setShowModal(true)}
          data-testid="add-customer-button"
          className="bg-sage-800 text-white px-6 py-3 rounded-full font-medium hover:bg-sage-900 transition-all active:scale-95 flex items-center gap-2 shadow-lg shadow-sage-900/20"
        >
          <Plus size={20} />
          Add Customer
        </button>
      </div>

      {/* Search */}
      <div className="mb-6">
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-stone-400" size={20} />
          <input
            type="text"
            data-testid="customer-search-input"
            placeholder="Search customers..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-3 bg-white border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600 focus:border-transparent transition-all"
          />
        </div>
      </div>

      {/* Customers Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredCustomers.map((customer) => (
          <div
            key={customer.id}
            data-testid={`customer-card-${customer.id}`}
            className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm hover:shadow-md transition-shadow"
          >
            <div className="flex items-start gap-4">
              <div className="w-12 h-12 rounded-full bg-sage-100 flex items-center justify-center flex-shrink-0">
                <User className="text-sage-700" size={24} />
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="font-semibold text-stone-900 text-lg truncate">{customer.name}</h3>
                <p className="text-sm text-stone-600 mt-1">{customer.phone}</p>
                {customer.email && (
                  <p className="text-sm text-stone-500 mt-1 truncate">{customer.email}</p>
                )}
                {customer.address && (
                  <p className="text-xs text-stone-500 mt-2 line-clamp-2">{customer.address}</p>
                )}
                <p className="text-xs text-stone-400 mt-3">
                  Member since {new Date(customer.created_at).toLocaleDateString()}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Add Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6" data-testid="customer-modal">
            <h2 className="text-2xl font-bold text-stone-900 mb-6" style={{ fontFamily: 'Outfit, sans-serif' }}>
              Add New Customer
            </h2>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Name *</label>
                <input
                  type="text"
                  data-testid="customer-name-input"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Phone *</label>
                <input
                  type="tel"
                  data-testid="customer-phone-input"
                  value={formData.phone}
                  onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  required
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Email</label>
                <input
                  type="email"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Address</label>
                <textarea
                  value={formData.address}
                  onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                  rows="3"
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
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
                  data-testid="save-customer-button"
                  className="flex-1 bg-sage-800 text-white py-3 rounded-full font-medium hover:bg-sage-900 transition-all active:scale-95 shadow-lg shadow-sage-900/20"
                >
                  Add Customer
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Customers;
