import { useState } from 'react';
import api, { errorMessage, fieldErrors } from '../api.js';
import { useAuth } from '../context/AuthContext.jsx';
import Field from '../components/Field.jsx';

export default function Profile() {
  const { user, setUser } = useAuth();
  const [form, setForm] = useState({ name: user.name, phone: user.phone });
  const [errors, setErrors] = useState({});
  const [msg, setMsg] = useState({ type: '', text: '' });
  const [busy, setBusy] = useState(false);

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const onSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setErrors({});
    setMsg({ type: '', text: '' });
    try {
      const res = await api.put('/users/me', form);
      setUser(res.data.user);
      setMsg({ type: 'success', text: 'Profile updated' });
    } catch (err) {
      setErrors(fieldErrors(err));
      setMsg({ type: 'error', text: errorMessage(err) });
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card narrow" onSubmit={onSubmit}>
      <h2>My profile</h2>
      {msg.text && <div className={`alert alert-${msg.type}`}>{msg.text}</div>}
      <Field label="Email (cannot be changed)"><input value={user.email} disabled /></Field>
      <Field label="Full name" error={errors.name}><input name="name" value={form.name} onChange={onChange} required /></Field>
      <Field label="Mobile number" error={errors.phone}><input name="phone" inputMode="numeric" maxLength={10} value={form.phone} onChange={onChange} required /></Field>
      <p className="muted">Member since {new Date(user.createdAt).toLocaleDateString()}</p>
      <button className="btn" disabled={busy}>{busy ? 'Saving…' : 'Save changes'}</button>
    </form>
  );
}
