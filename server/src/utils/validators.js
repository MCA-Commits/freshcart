const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const PHONE_RE = /^[6-9]\d{9}$/;

function validateRegister({ name, email, phone, password }) {
  const errors = {};
  if (!name || name.trim().length < 2) errors.name = 'Name must be at least 2 characters';
  if (!email || !EMAIL_RE.test(email)) errors.email = 'Enter a valid email address';
  if (!phone || !PHONE_RE.test(phone)) errors.phone = 'Enter a valid 10-digit mobile number';
  if (!password) errors.password = 'Password is required';
  return errors;
}

function validateProfile({ name, phone }) {
  const errors = {};
  if (name !== undefined && name.trim().length < 2) errors.name = 'Name must be at least 2 characters';
  if (phone !== undefined && !PHONE_RE.test(phone)) errors.phone = 'Enter a valid 10-digit mobile number';
  return errors;
}

module.exports = { EMAIL_RE, PHONE_RE, validateRegister, validateProfile };
