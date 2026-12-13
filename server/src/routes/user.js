const express = require('express');
const jwt = require('jsonwebtoken');
const crypto = require('crypto');
const User = require('../models/User');
const auth = require('../middleware/auth');
const asyncHandler = require('../utils/asyncHandler');
const { validateProfile } = require('../utils/validators');
const { checkPasswordStrength } = require('../utils/pyService');
const addressRoutes = require('./address');

const router = express.Router();
router.use(auth);

// GET /api/users/me
router.get('/me', (req, res) => res.json({ user: req.user }));

// PUT /api/users/me   (email is intentionally not editable here)
router.put(
  '/me',
  asyncHandler(async (req, res) => {
    const { name, phone } = req.body;
    const errors = validateProfile({ name, phone });
    if (Object.keys(errors).length) return res.status(400).json({ message: 'Validation failed', errors });

    if (name !== undefined) req.user.name = name.trim();
    if (phone !== undefined) req.user.phone = phone;
    await req.user.save();
    res.json({ user: req.user });
  })
);

// PUT /api/users/change-password
router.put(
  '/change-password',
  asyncHandler(async (req, res) => {
    const { currentPassword, newPassword } = req.body;
    if (!currentPassword || !newPassword) {
      return res.status(400).json({ message: 'Current and new password are required' });
    }

    const user = await User.findById(req.user._id).select('+passwordHash');
    if (!(await user.checkPassword(currentPassword))) {
      return res.status(400).json({ message: 'Current password is incorrect', errors: { currentPassword: 'Incorrect password' } });
    }
    if (currentPassword === newPassword) {
      return res.status(400).json({ message: 'New password must be different', errors: { newPassword: 'Must differ from current password' } });
    }

    const strength = await checkPasswordStrength({ password: newPassword, email: user.email, name: user.name });
    if (!strength.valid) {
      return res.status(400).json({ message: 'Password is too weak', errors: { newPassword: strength.feedback.join('. ') } });
    }

    await user.setPassword(newPassword);
    await user.save();

    // Older tokens are now invalid, so hand back a fresh one for this session.
    const token = jwt.sign({ id: user._id, jti: crypto.randomUUID() }, process.env.JWT_SECRET, {
      expiresIn: process.env.JWT_EXPIRES_IN || '7d',
    });
    res.json({ message: 'Password updated', token });
  })
);

router.use('/me/addresses', addressRoutes);

module.exports = router;
