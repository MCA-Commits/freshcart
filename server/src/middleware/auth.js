const jwt = require('jsonwebtoken');
const User = require('../models/User');
const TokenBlacklist = require('../models/TokenBlacklist');
const asyncHandler = require('../utils/asyncHandler');

module.exports = asyncHandler(async (req, res, next) => {
  const header = req.headers.authorization || '';
  const token = header.startsWith('Bearer ') ? header.slice(7) : null;
  if (!token) return res.status(401).json({ message: 'Not authenticated' });

  let payload;
  try {
    payload = jwt.verify(token, process.env.JWT_SECRET);
  } catch {
    return res.status(401).json({ message: 'Session expired. Please log in again.' });
  }

  if (await TokenBlacklist.exists({ jti: payload.jti })) {
    return res.status(401).json({ message: 'You have been logged out. Please log in again.' });
  }

  const user = await User.findById(payload.id);
  if (!user) return res.status(401).json({ message: 'User no longer exists' });

  // Reject tokens issued before the last password change.
  if (user.passwordChangedAt && Math.floor(user.passwordChangedAt.getTime() / 1000) > payload.iat) {
    return res.status(401).json({ message: 'Password was changed. Please log in again.' });
  }

  req.user = user;
  req.tokenPayload = payload;
  next();
});
