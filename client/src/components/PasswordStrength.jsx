import { useEffect, useState } from 'react';
import api from '../api.js';

// Calls the Node API, which asks the Python service to score the password.
export default function PasswordStrength({ password, email = '', name = '' }) {
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!password) return setResult(null);
    const t = setTimeout(() => {
      api.post('/auth/password-strength', { password, email, name }).then((r) => setResult(r.data)).catch(() => setResult(null));
    }, 350);
    return () => clearTimeout(t);
  }, [password, email, name]);

  if (!result) return null;
  return (
    <div className="strength">
      <div className="bar"><div className={`fill s${result.score}`} style={{ width: `${(result.score + 1) * 20}%` }} /></div>
      <small>Strength: <b>{result.label}</b>{result.feedback.length ? ` — ${result.feedback.join(', ')}` : ''}</small>
    </div>
  );
}
