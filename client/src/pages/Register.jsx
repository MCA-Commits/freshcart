import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import { errorMessage, fieldErrors } from '../api.js';
import Field from '../components/Field.jsx';
import PasswordStrength from '../components/PasswordStrength.jsx';

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: '', email: '', phone: '', password: '', confirm: '' });
  const [errors, setErrors] = useState({});
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const onSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (form.password !== form.confirm) return setErrors({ confirm: 'Passwords do not match' });
    setErrors({});
    setBusy(true);
    try {
      const { confirm, ...payload } = form;
      await register(payload);
      navigate('/profile', { replace: true });
    } catch (err) {
      setErrors(fieldErrors(err));
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card narrow" onSubmit={onSubmit}>
      <h2>Create your account</h2>
      {error && <div className="alert alert-error">{error}</div>}
      <Field label="Full name" error={errors.name}><input name="name" value={form.name} onChange={onChange} required /></Field>
      <Field label="Email" error={errors.email}><input name="email" type="email" value={form.email} onChange={onChange} required /></Field>
      <Field label="Mobile number" error={errors.phone}><input name="phone" inputMode="numeric" maxLength={10} value={form.phone} onChange={onChange} required /></Field>
      <Field label="Password" error={errors.password}><input name="password" type="password" value={form.password} onChange={onChange} required /></Field>
      <PasswordStrength password={form.password} email={form.email} name={form.name} />
      <Field label="Confirm password" error={errors.confirm}><input name="confirm" type="password" value={form.confirm} onChange={onChange} required /></Field>
      <button className="btn" disabled={busy}>{busy ? 'Creating account…' : 'Sign up'}</button>
      <p className="muted">Already registered? <Link to="/login">Log in</Link></p>
    </form>
  );
}
