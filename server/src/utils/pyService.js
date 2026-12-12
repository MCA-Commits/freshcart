// Talks to the Python (Flask) validation microservice.
// If the service is down, simple Node fallbacks keep the API working.
const BASE = process.env.PY_SERVICE_URL || 'http://localhost:8000';

async function call(path, body) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 2500);
  try {
    const res = await fetch(`${BASE}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal: ctrl.signal,
    });
    if (!res.ok) throw new Error(`Python service responded ${res.status}`);
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}

async function checkPasswordStrength({ password = '', email = '', name = '' }) {
  try {
    return await call('/password-strength', { password, email, name });
  } catch (err) {
    console.warn('[pyService] password check fallback:', err.message);
    const ok = password.length >= 8 && /[a-z]/.test(password) && /[A-Z]/.test(password) && /\d/.test(password);
    return {
      valid: ok,
      score: ok ? 3 : 1,
      label: ok ? 'good' : 'weak',
      feedback: ok ? [] : ['Use at least 8 characters with upper-case, lower-case letters and a number'],
      source: 'node-fallback',
    };
  }
}

async function validateAddress(address) {
  try {
    return await call('/validate-address', address);
  } catch (err) {
    console.warn('[pyService] address check fallback:', err.message);
    const errors = {};
    if (!/^[1-9][0-9]{5}$/.test(address.pincode || '')) errors.pincode = 'Enter a valid 6-digit pincode';
    if (!/^[6-9]\d{9}$/.test(address.phone || '')) errors.phone = 'Enter a valid 10-digit mobile number';
    return { valid: Object.keys(errors).length === 0, errors, source: 'node-fallback' };
  }
}

module.exports = { checkPasswordStrength, validateAddress };
