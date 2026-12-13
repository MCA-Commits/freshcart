import React, { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { addressApi } from '../api/client';
import { useAuth } from '../context/AuthContext';

const INITIAL_FORM = {
  label: 'Home',
  fullName: '',
  phone: '',
  street: '',
  landmark: '',
  city: '',
  state: '',
  postalCode: '',
  isDefault: false
};

export default function AddressesPage() {
  const { user, authLoading } = useAuth();
  const [addresses, setAddresses] = useState([]);
  const [form, setForm] = useState(INITIAL_FORM);
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState({ type: '', text: '' });

  const loadAddresses = useCallback(async () => {
    setLoading(true);
    try {
      const res = await addressApi.getAddresses();
      setAddresses(res.addresses || []);
    } catch (err) {
      setMsg({ type: 'danger', text: err.message });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user) {
      loadAddresses();
    } else if (!authLoading) {
      setLoading(false);
    }
  }, [user, authLoading, loadAddresses]);

  if (authLoading) {
    return <div className="container py-5 text-center text-muted">Loading addresses...</div>;
  }

  if (!user) {
    return (
      <div className="container pb-5">
        <div className="alert alert-warning d-flex justify-content-between align-items-center">
          <span>Please log in to manage your delivery addresses.</span>
          <Link to="/login" state={{ from: '/addresses' }} className="btn btn-sm btn-success">
            Login
          </Link>
        </div>
      </div>
    );
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMsg({ type: '', text: '' });
    setSaving(true);
    try {
      if (editingId) {
        await addressApi.updateAddress(editingId, form);
        setMsg({ type: 'success', text: 'Delivery address updated.' });
      } else {
        await addressApi.createAddress(form);
        setMsg({ type: 'success', text: 'Delivery address added.' });
      }
      setForm(INITIAL_FORM);
      setEditingId(null);
      await loadAddresses();
    } catch (err) {
      setMsg({ type: 'danger', text: err.message });
    } finally {
      setSaving(false);
    }
  };

  const handleEdit = (addr) => {
    setEditingId(addr.id);
    setForm({
      label: addr.label || 'Home',
      fullName: addr.fullName || '',
      phone: addr.phone || '',
      street: addr.street || '',
      landmark: addr.landmark || '',
      city: addr.city || '',
      state: addr.state || '',
      postalCode: addr.postalCode || '',
      isDefault: Boolean(addr.isDefault)
    });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSetDefault = async (addressId) => {
    try {
      await addressApi.setDefaultAddress(addressId);
      setMsg({ type: 'success', text: 'Default delivery address updated.' });
      await loadAddresses();
    } catch (err) {
      setMsg({ type: 'danger', text: err.message });
    }
  };

  const handleDelete = async (addressId) => {
    if (!window.confirm('Delete this delivery address?')) return;
    try {
      await addressApi.deleteAddress(addressId);
      setMsg({ type: 'success', text: 'Delivery address removed.' });
      await loadAddresses();
    } catch (err) {
      setMsg({ type: 'danger', text: err.message });
    }
  };

  return (
    <div className="container pb-5">
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="mb-0">Saved Delivery Addresses</h2>
        <Link to="/checkout" className="btn btn-outline-success btn-sm">
          Go to Checkout
        </Link>
      </div>

      {msg.text && <div className={`alert alert-${msg.type} py-2 small`}>{msg.text}</div>}

      <div className="row g-4">
        <div className="col-lg-5">
          <div className="card shadow-sm">
            <div className="card-body">
              <h5 className="card-title mb-3">
                {editingId ? 'Edit Delivery Address' : 'Add New Address'}
              </h5>
              <form onSubmit={handleSubmit}>
                <div className="row g-2">
                  <div className="col-4">
                    <label className="form-label small">Label</label>
                    <select
                      className="form-select form-select-sm"
                      value={form.label}
                      onChange={(e) => setForm({ ...form, label: e.target.value })}
                    >
                      <option value="Home">Home</option>
                      <option value="Work">Work</option>
                      <option value="Other">Other</option>
                    </select>
                  </div>
                  <div className="col-8">
                    <label className="form-label small">Full Name *</label>
                    <input
                      className="form-control form-control-sm"
                      value={form.fullName}
                      onChange={(e) => setForm({ ...form, fullName: e.target.value })}
                      required
                    />
                  </div>
                  <div className="col-6">
                    <label className="form-label small">Mobile (10 digits) *</label>
                    <input
                      className="form-control form-control-sm"
                      inputMode="numeric"
                      maxLength={10}
                      value={form.phone}
                      onChange={(e) => setForm({ ...form, phone: e.target.value })}
                      required
                    />
                  </div>
                  <div className="col-6">
                    <label className="form-label small">Postal Code *</label>
                    <input
                      className="form-control form-control-sm"
                      inputMode="numeric"
                      maxLength={6}
                      value={form.postalCode}
                      onChange={(e) => setForm({ ...form, postalCode: e.target.value })}
                      required
                    />
                  </div>
                  <div className="col-12">
                    <label className="form-label small">Street / Flat / Building *</label>
                    <input
                      className="form-control form-control-sm"
                      value={form.street}
                      onChange={(e) => setForm({ ...form, street: e.target.value })}
                      required
                    />
                  </div>
                  <div className="col-12">
                    <label className="form-label small">Landmark (optional)</label>
                    <input
                      className="form-control form-control-sm"
                      value={form.landmark}
                      onChange={(e) => setForm({ ...form, landmark: e.target.value })}
                    />
                  </div>
                  <div className="col-6">
                    <label className="form-label small">City *</label>
                    <input
                      className="form-control form-control-sm"
                      value={form.city}
                      onChange={(e) => setForm({ ...form, city: e.target.value })}
                      required
                    />
                  </div>
                  <div className="col-6">
                    <label className="form-label small">State *</label>
                    <input
                      className="form-control form-control-sm"
                      value={form.state}
                      onChange={(e) => setForm({ ...form, state: e.target.value })}
                      required
                    />
                  </div>
                  <div className="col-12 mt-2">
                    <div className="form-check">
                      <input
                        id="defaultAddrCheck"
                        type="checkbox"
                        className="form-check-input"
                        checked={form.isDefault}
                        onChange={(e) => setForm({ ...form, isDefault: e.target.checked })}
                      />
                      <label htmlFor="defaultAddrCheck" className="form-check-label small">
                        Set as default delivery address
                      </label>
                    </div>
                  </div>
                </div>
                <div className="d-flex gap-2 mt-3">
                  <button type="submit" className="btn btn-success btn-sm" disabled={saving}>
                    {saving ? 'Saving...' : editingId ? 'Update Address' : 'Save Address'}
                  </button>
                  {editingId && (
                    <button
                      type="button"
                      className="btn btn-outline-secondary btn-sm"
                      onClick={() => {
                        setEditingId(null);
                        setForm(INITIAL_FORM);
                      }}
                    >
                      Cancel
                    </button>
                  )}
                </div>
              </form>
            </div>
          </div>
        </div>

        <div className="col-lg-7">
          {loading ? (
            <div className="text-muted py-4">Loading saved addresses...</div>
          ) : addresses.length === 0 ? (
            <div className="card p-4 text-muted">No saved addresses yet. Add one on the left.</div>
          ) : (
            <div className="row g-3">
              {addresses.map((addr) => (
                <div key={addr.id} className="col-12">
                  <div className="card shadow-sm">
                    <div className="card-body">
                      <div className="d-flex justify-content-between align-items-center mb-1">
                        <div>
                          <span className="badge bg-light text-dark border me-2">{addr.label}</span>
                          <strong>{addr.fullName}</strong> · <span className="text-muted">{addr.phone}</span>
                        </div>
                        {addr.isDefault && <span className="badge bg-success">Default</span>}
                      </div>
                      <p className="mb-2 small text-muted">
                        {addr.street}
                        {addr.landmark ? `, ${addr.landmark}` : ''}, {addr.city}, {addr.state} -{' '}
                        {addr.postalCode}
                      </p>
                      <div className="d-flex gap-2">
                        <button
                          type="button"
                          className="btn btn-sm btn-outline-primary"
                          onClick={() => handleEdit(addr)}
                        >
                          Edit
                        </button>
                        {!addr.isDefault && (
                          <button
                            type="button"
                            className="btn btn-sm btn-outline-success"
                            onClick={() => handleSetDefault(addr.id)}
                          >
                            Set Default
                          </button>
                        )}
                        <button
                          type="button"
                          className="btn btn-sm btn-outline-danger"
                          onClick={() => handleDelete(addr.id)}
                        >
                          Delete
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
