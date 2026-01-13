import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import { toast } from 'sonner';
import { Plus, Trash2, UserCog } from 'lucide-react';

const Users = () => {
  const [users, setUsers] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    name: '',
    role: 'cashier',
  });

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      const response = await api.get('/users');
      setUsers(response.data);
    } catch (error) {
      toast.error('Failed to fetch users');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      await api.post('/auth/register', formData);
      toast.success('User created successfully');
      fetchUsers();
      closeModal();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create user');
    }
  };

  const handleDelete = async (userId) => {
    if (!window.confirm('Are you sure you want to delete this user?')) return;

    try {
      await api.delete(`/users/${userId}`);
      toast.success('User deleted successfully');
      fetchUsers();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Delete failed');
    }
  };

  const closeModal = () => {
    setShowModal(false);
    setFormData({ email: '', password: '', name: '', role: 'cashier' });
  };

  const getRoleBadgeColor = (role) => {
    switch (role) {
      case 'admin':
        return 'bg-purple-100 text-purple-700';
      case 'cashier':
        return 'bg-blue-100 text-blue-700';
      case 'inventory_manager':
        return 'bg-orange-100 text-orange-700';
      default:
        return 'bg-stone-100 text-stone-700';
    }
  };

  return (
    <div className="p-8" data-testid="users-page">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-4xl font-bold text-stone-900" style={{ fontFamily: 'Outfit, sans-serif' }}>
          User Management
        </h1>
        <button
          onClick={() => setShowModal(true)}
          data-testid="add-user-button"
          className="bg-sage-800 text-white px-6 py-3 rounded-full font-medium hover:bg-sage-900 transition-all active:scale-95 flex items-center gap-2 shadow-lg shadow-sage-900/20"
        >
          <Plus size={20} />
          Add User
        </button>
      </div>

      {/* Users Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {users.map((user) => (
          <div
            key={user.id}
            data-testid={`user-card-${user.id}`}
            className="bg-white p-6 rounded-xl border border-stone-200 shadow-sm hover:shadow-md transition-shadow"
          >
            <div className="flex items-start justify-between mb-4">
              <div className="w-12 h-12 rounded-full bg-sage-100 flex items-center justify-center flex-shrink-0">
                <UserCog className="text-sage-700" size={24} />
              </div>
              <span className={`px-3 py-1 text-xs font-medium rounded-full ${getRoleBadgeColor(user.role)}`}>
                {user.role.replace('_', ' ')}
              </span>
            </div>
            <h3 className="font-semibold text-stone-900 text-lg mb-1">{user.name}</h3>
            <p className="text-sm text-stone-600 mb-4">{user.email}</p>
            <div className="flex items-center justify-between pt-4 border-t border-stone-100">
              <p className="text-xs text-stone-400">
                Joined {new Date(user.created_at).toLocaleDateString()}
              </p>
              <button
                onClick={() => handleDelete(user.id)}
                data-testid={`delete-user-${user.id}`}
                className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
              >
                <Trash2 size={18} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Add Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6" data-testid="user-modal">
            <h2 className="text-2xl font-bold text-stone-900 mb-6" style={{ fontFamily: 'Outfit, sans-serif' }}>
              Add New User
            </h2>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Name *</label>
                <input
                  type="text"
                  data-testid="user-name-input"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Email *</label>
                <input
                  type="email"
                  data-testid="user-email-input"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  required
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Password *</label>
                <input
                  type="password"
                  data-testid="user-password-input"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  required
                  minLength="6"
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-stone-700 mb-2">Role *</label>
                <select
                  data-testid="user-role-select"
                  value={formData.role}
                  onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                  className="w-full px-4 py-2 border border-stone-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sage-600"
                >
                  <option value="cashier">Cashier</option>
                  <option value="inventory_manager">Inventory Manager</option>
                  <option value="admin">Admin</option>
                </select>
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
                  data-testid="save-user-button"
                  className="flex-1 bg-sage-800 text-white py-3 rounded-full font-medium hover:bg-sage-900 transition-all active:scale-95 shadow-lg shadow-sage-900/20"
                >
                  Create User
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Users;
