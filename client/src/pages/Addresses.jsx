import { useEffect, useState } from 'react';
import api, { errorMessage, fieldErrors } from '../api.js';
import Field from '../components/Field.jsx';

const EMPTY = { label: 'Home', fullName: '', phone: '', line1: '', line2: '', city: '', state: '', pincode: '', isDefault: false };

export default function Addresses() {
  const [addresses, setAddresses] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [editingId, setEditingId] = useState(null);
  const [errors, setErrors] = useState({});
  const [msg, setMsg] = useState({ type: '', text: '' });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/users/me/addresses').then((r) => setAddresses(r.data.addresses)).finally(() => setLoading(false));
  }, []);

  const onChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm({ ...form, [name]: type === 'checkbox' ? checked : value });
  };

  const reset = () => { setForm(EMPTY); setEditingId(null); setErrors({}); };

  const run = async (request, okText) => {
    setMsg({ type: '', text: '' });
    try {
      const res = await request();
      setAddresses(res.data.addresses);
      setMsg({ type: 'success', text: okText });
      return true;
    } catch (err) {
      setErrors(fieldErrors(err));
      setMsg({ type: 'error', text: errorMessage(err) });
      return false;
    }
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    setErrors({});
    const ok = editingId
      ? await run(() => api.put(`/users/me/addresses/${editingId}`, form), 'Address updated')
      : await run(() => api.post('/users/me/addresses', form), 'Address added');
    if (ok) reset();
  };

  const startEdit = (a) => {
    setEditingId(a._id);
    setForm({ label: a.label, fullName: a.fullName, phone: a.phone, line1: a.line1, line2: a.line2 || '', city: a.city, state: a.state, pincode: a.pincode, isDefault: a.isDefault });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const remove = (id) => window.confirm('Delete this address?') && run(() => api.delete(`/users/me/addresses/${id}`), 'Address deleted');
  const makeDefault = (id) => run(() => api.patch(`/users/me/addresses/${id}/default`), 'Default address updated');

  return (
    <>
      <form className="card" onSubmit={onSubmit}>
        <h2>{editingId ? 'Edit address' : 'Add a new address'}</h2>
        {msg.text && <div className={`alert alert-${msg.type}`}>{msg.text}</div>}
        <div className="grid">
          <Field label="Label" error={errors.label}>
            <select name="label" value={form.label} onChange={onChange}><option>Home</option><option>Work</option><option>Other</option></select>
          </Field>
          <Field label="Full name" error={errors.fullName}><input name="fullName" value={form.fullName} onChange={onChange} required /></Field>
          <Field label="Mobile number" error={errors.phone}><input name="phone" inputMode="numeric" maxLength={10} value={form.phone} onChange={onChange} required /></Field>
          <Field label="Pincode" error={errors.pincode}><input name="pincode" inputMode="numeric" maxLength={6} value={form.pincode} onChange={onChange} required /></Field>
          <Field label="Address line 1" error={errors.line1}><input name="line1" value={form.line1} onChange={onChange} required /></Field>
          <Field label="Address line 2 (optional)"><input name="line2" value={form.line2} onChange={onChange} /></Field>
          <Field label="City" error={errors.city}><input name="city" value={form.city} onChange={onChange} required /></Field>
          <Field label="State" error={errors.state}><input name="state" value={form.state} onChange={onChange} required /></Field>
        </div>
        <label className="check"><input type="checkbox" name="isDefault" checked={form.isDefault} onChange={onChange} /> Make this my default address</label>
        <div className="row">
          <button className="btn">{editingId ? 'Update address' : 'Save address'}</button>
          {editingId && <button type="button" className="btn btn-outline" onClick={reset}>Cancel</button>}
        </div>
      </form>

      <h2 className="section-title">Saved addresses</h2>
      {loading ? <p className="muted">Loading…</p> : addresses.length === 0 ? <p className="muted">No addresses yet.</p> : (
        <div className="grid">
          {addresses.map((a) => (
            <div className="card address" key={a._id}>
              <div className="row between">
                <b>{a.label}</b>
                {a.isDefault && <span className="badge">Default</span>}
              </div>
              <p>{a.fullName} · {a.phone}</p>
              <p className="muted">{a.line1}{a.line2 ? `, ${a.line2}` : ''}<br />{a.city}, {a.state} – {a.pincode}</p>
              <div className="row">
                <button className="link" onClick={() => startEdit(a)}>Edit</button>
                {!a.isDefault && <button className="link" onClick={() => makeDefault(a._id)}>Set default</button>}
                <button className="link danger" onClick={() => remove(a._id)}>Delete</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  );
}
