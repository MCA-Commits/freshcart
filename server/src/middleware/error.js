module.exports = (err, _req, res, _next) => {
  if (err.code === 11000) {
    return res.status(409).json({ message: 'An account with this email already exists', errors: { email: 'Email already registered' } });
  }
  if (err.name === 'ValidationError') {
    const errors = Object.fromEntries(Object.entries(err.errors).map(([k, v]) => [k, v.message]));
    return res.status(400).json({ message: 'Validation failed', errors });
  }
  if (err.name === 'CastError') {
    return res.status(400).json({ message: 'Invalid id' });
  }
  console.error(err);
  res.status(500).json({ message: 'Something went wrong on the server' });
};
