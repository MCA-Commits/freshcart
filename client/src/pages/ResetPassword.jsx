import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import api, { errorMessage, fieldErrors } from '../api.js';
import Field from '../components/Field.jsx';
import PasswordStrength from '../components/PasswordStrength.jsx';

export default function ResetPassword() {
  const { token } = useParams();
  const navigate = useNavigate();
  const [form, setForm] = useState({ password: '', confirm: '' });
  const [errors, setErrors] = useState({});
  const [error, setError] = useState('');
  const [done, setDone] = useState(false);

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const onSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (form.password !== form.confirm) return setErrors({ confirm: 'Passwords do not match' });
    setErrors({});
    try {
      await api.post(`/auth/reset-password/${token}`, { password: form.password });
      setDone(true);
      setTimeout(() => navigate('/login'), 2000);
    } catch (err) {
      setErrors(fieldErrors(err));
      setError(errorMessage(err));
    }
  };

  if (done) return <div className="card narrow"><div className="alert alert-success">Password reset! Redirecting to login…</div></div>;

  return (
    <form className="card narrow" onSubmit={onSubmit}>
      <h2>Set a new password</h2>
      {error && <div className="alert alert-error">{error}</div>}
      <Field label="New password" error={errors.password}><input name="password" type="password" value={form.password} onChange={onChange} required /></Field>
      <PasswordStrength password={form.password} />
      <Field label="Confirm password" error={errors.confirm}><input name="confirm" type="password" value={form.confirm} onChange={onChange} required /></Field>
      <button className="btn">Reset password</button>
      <p className="muted"><Link to="/login">Back to login</Link></p>
    </form>
  );
}
