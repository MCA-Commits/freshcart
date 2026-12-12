import { useState } from 'react';
import api, { errorMessage, fieldErrors } from '../api.js';
import { useAuth } from '../context/AuthContext.jsx';
import Field from '../components/Field.jsx';
import PasswordStrength from '../components/PasswordStrength.jsx';

export default function ChangePassword() {
  const { user, replaceToken } = useAuth();
  const [form, setForm] = useState({ currentPassword: '', newPassword: '', confirm: '' });
  const [errors, setErrors] = useState({});
  const [msg, setMsg] = useState({ type: '', text: '' });
  const [busy, setBusy] = useState(false);

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const onSubmit = async (e) => {
    e.preventDefault();
    setMsg({ type: '', text: '' });
    if (form.newPassword !== form.confirm) return setErrors({ confirm: 'Passwords do not match' });
    setErrors({});
    setBusy(true);
    try {
      const res = await api.put('/users/change-password', { currentPassword: form.currentPassword, newPassword: form.newPassword });
      replaceToken(res.data.token);
      setForm({ currentPassword: '', newPassword: '', confirm: '' });
      setMsg({ type: 'success', text: 'Password updated. Other devices have been logged out.' });
    } catch (err) {
      setErrors(fieldErrors(err));
      setMsg({ type: 'error', text: errorMessage(err) });
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card narrow" onSubmit={onSubmit}>
      <h2>Change password</h2>
      {msg.text && <div className={`alert alert-${msg.type}`}>{msg.text}</div>}
      <Field label="Current password" error={errors.currentPassword}><input name="currentPassword" type="password" value={form.currentPassword} onChange={onChange} required /></Field>
      <Field label="New password" error={errors.newPassword}><input name="newPassword" type="password" value={form.newPassword} onChange={onChange} required /></Field>
      <PasswordStrength password={form.newPassword} email={user.email} name={user.name} />
      <Field label="Confirm new password" error={errors.confirm}><input name="confirm" type="password" value={form.confirm} onChange={onChange} required /></Field>
      <button className="btn" disabled={busy}>{busy ? 'Updating…' : 'Update password'}</button>
    </form>
  );
}
