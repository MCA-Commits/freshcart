import { useState } from 'react';
import { Link } from 'react-router-dom';
import api, { errorMessage } from '../api.js';
import Field from '../components/Field.jsx';

export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [msg, setMsg] = useState({ type: '', text: '' });
  const [devLink, setDevLink] = useState('');
  const [busy, setBusy] = useState(false);

  const onSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setDevLink('');
    try {
      const res = await api.post('/auth/forgot-password', { email });
      setMsg({ type: 'success', text: res.data.message });
      if (res.data.devResetLink) setDevLink(res.data.devResetLink);
    } catch (err) {
      setMsg({ type: 'error', text: errorMessage(err) });
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card narrow" onSubmit={onSubmit}>
      <h2>Forgot password</h2>
      {msg.text && <div className={`alert alert-${msg.type}`}>{msg.text}</div>}
      {devLink && <div className="alert alert-info">Dev mode only — <a href={devLink}>open reset link</a></div>}
      <Field label="Registered email"><input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required /></Field>
      <button className="btn" disabled={busy}>{busy ? 'Sending…' : 'Send reset link'}</button>
      <p className="muted"><Link to="/login">Back to login</Link></p>
    </form>
  );
}
