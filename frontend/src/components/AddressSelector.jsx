import React, { useState } from 'react';
import { addressApi } from '../api/client';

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

export default function AddressSelector({
  addresses,
  selectedAddressId,
  onSelectAddress,
  onAddressCreated
}) {
  const [showForm, setShowForm] = useState(addresses.length === 0);
  const [form, setForm] = useState(INITIAL_FORM);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const required = ['fullName', 'phone', 'street', 'city', 'state', 'postalCode'];
    const missing = required.filter((field) => !String(form[field] || '').trim());
    if (missing.length > 0) {
      setError(`Please fill in required fields: ${missing.join(', ')}`);
      return;
    }

    const cleanPhone = String(form.phone || '').replace(/\s+/g, '');
    if (!/^[0-9]{10}$/.test(cleanPhone)) {
      setError('Phone number must be a valid 10-digit number.');
      return;
    }

    const cleanPostal = String(form.postalCode || '').trim();
    if (!/^[0-9]{5,6}$/.test(cleanPostal)) {
      setError('Postal code must be a valid 5 or 6-digit code.');
      return;
    }

    setSaving(true);
    try {
      const res = await addressApi.createAddress(form);
      setForm(INITIAL_FORM);
      setShowForm(false);
      onAddressCreated(res.address);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="card shadow-sm mb-3">
      <div className="card-header bg-white d-flex justify-content-between align-items-center">
        <span className="fw-semibold">Delivery Address</span>
        <button
          type="button"
          className="btn btn-sm btn-outline-success"
          onClick={() => setShowForm((prev) => !prev)}
        >
          {showForm ? 'Cancel' : '+ Add New Address'}
        </button>
      </div>

      <div className="card-body">
        {addresses.length === 0 && !showForm && (
          <div className="alert alert-warning mb-0">
            No saved delivery addresses found. Please add a delivery address to continue.
          </div>
        )}

        {addresses.length > 0 && (
          <div className="d-flex flex-column gap-2 mb-3">
            {addresses.map((addr) => (
              <label
                key={addr.id}
                className={`border rounded p-3 d-flex align-items-start gap-2 ${
                  selectedAddressId === addr.id ? 'border-success bg-light' : ''
                }`}
                style={{ cursor: 'pointer' }}
              >
                <input
                  type="radio"
                  name="selectedAddress"
                  className="form-check-input mt-1"
                  checked={selectedAddressId === addr.id}
                  onChange={() => onSelectAddress(addr.id)}
                />
                <div className="flex-grow-1">
                  <div className="d-flex align-items-center gap-2">
                    <span className="fw-semibold">{addr.fullName}</span>
                    <span className="badge bg-secondary">{addr.label}</span>
                    {addr.isDefault && <span className="badge bg-success">Default</span>}
                  </div>
                  <div className="small text-muted">
                    {addr.street}
                    {addr.landmark ? `, ${addr.landmark}` : ''}, {addr.city}, {addr.state} -{' '}
                    {addr.postalCode}
                  </div>
                  <div className="small">Phone: {addr.phone}</div>
                </div>
              </label>
            ))}
          </div>
        )}

        {showForm && (
          <form onSubmit={handleSubmit} className="border rounded p-3 bg-light">
            <h6 className="mb-3">Add New Delivery Address</h6>
            {error && <div className="alert alert-danger py-2 small">{error}</div>}

            <div className="row g-2">
              <div className="col-md-4">
                <label className="form-label small">Address Type</label>
                <select
                  name="label"
                  className="form-select form-select-sm"
                  value={form.label}
                  onChange={handleChange}
                >
                  <option value="Home">Home</option>
                  <option value="Work">Work</option>
                  <option value="Other">Other</option>
                </select>
              </div>
              <div className="col-md-4">
                <label className="form-label small">Full Name *</label>
                <input
                  type="text"
                  name="fullName"
                  className="form-control form-control-sm"
                  value={form.fullName}
                  onChange={handleChange}
                  required
                />
              </div>
              <div className="col-md-4">
                <label className="form-label small">10-Digit Phone *</label>
                <input
                  type="tel"
                  name="phone"
                  className="form-control form-control-sm"
                  value={form.phone}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="col-md-8">
                <label className="form-label small">Street / House / Flat *</label>
                <input
                  type="text"
                  name="street"
                  className="form-control form-control-sm"
                  value={form.street}
                  onChange={handleChange}
                  required
                />
              </div>
              <div className="col-md-4">
                <label className="form-label small">Landmark</label>
                <input
                  type="text"
                  name="landmark"
                  className="form-control form-control-sm"
                  value={form.landmark}
                  onChange={handleChange}
                />
              </div>

              <div className="col-md-4">
                <label className="form-label small">City *</label>
                <input
                  type="text"
                  name="city"
                  className="form-control form-control-sm"
                  value={form.city}
                  onChange={handleChange}
                  required
                />
              </div>
              <div className="col-md-4">
                <label className="form-label small">State *</label>
                <input
                  type="text"
                  name="state"
                  className="form-control form-control-sm"
                  value={form.state}
                  onChange={handleChange}
                  required
                />
              </div>
              <div className="col-md-4">
                <label className="form-label small">Postal Code *</label>
                <input
                  type="text"
                  name="postalCode"
                  className="form-control form-control-sm"
                  value={form.postalCode}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="col-12 mt-2">
                <div className="form-check">
                  <input
                    id="isDefaultAddress"
                    type="checkbox"
                    name="isDefault"
                    className="form-check-input"
                    checked={form.isDefault}
                    onChange={handleChange}
                  />
                  <label htmlFor="isDefaultAddress" className="form-check-label small">
                    Set as default delivery address
                  </label>
                </div>
              </div>
            </div>

            <div className="mt-3">
              <button type="submit" className="btn btn-sm btn-success" disabled={saving}>
                {saving ? 'Saving...' : 'Save & Use Address'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
