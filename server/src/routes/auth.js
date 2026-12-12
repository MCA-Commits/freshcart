const express = require('express');
const jwt = require('jsonwebtoken');
const crypto = require('crypto');
const User = require('../models/User');
const TokenBlacklist = require('../models/TokenBlacklist');
const auth = require('../middleware/auth');
const asyncHandler = require('../utils/asyncHandler');
const { EMAIL_RE, validateRegister } = require('../utils/validators');
const { checkPasswordStrength } = require('../utils/pyService');

const router = express.Router();

const signToken = (user) =>
  jwt.sign({ id: user._id, jti: crypto.randomUUID() }, process.env.JWT_SECRET, {
    expiresIn: process.env.JWT_EXPIRES_IN || '7d',
  });

const sha256 = (v) => crypto.createHash('sha256').update(v).digest('hex');

// POST /api/auth/password-strength  (public, powers the live strength meter)
router.post(
  '/password-strength',
  asyncHandler(async (req, res) => {
    const { password = '', email = '', name = '' } = req.body;
    res.json(await checkPasswordStrength({ password, email, name }));
  })
);

// POST /api/auth/register
router.post(
  '/register',
  asyncHandler(async (req, res) => {
    const { name, email, phone, password } = req.body;
    const errors = validateRegister(req.body);
    if (Object.keys(errors).length) return res.status(400).json({ message: 'Validation failed', errors });

    const strength = await checkPasswordStrength({ password, email, name });
    if (!strength.valid) {
      return res.status(400).json({
        message: 'Password is too weak',
        errors: { password: strength.feedback.join('. ') },
      });
    }

    const user = new User({ name: name.trim(), email, phone });
    await user.setPassword(password);
    user.passwordChangedAt = null; // brand-new account, no previous tokens
    await user.save();

    res.status(201).json({ token: signToken(user), user });
  })
);

// POST /api/auth/login
router.post(
  '/login',
  asyncHandler(async (req, res) => {
    const { email, password } = req.body;
    if (!email || !EMAIL_RE.test(email) || !password) {
      return res.status(400).json({ message: 'Email and password are required' });
    }
    const user = await User.findOne({ email: email.toLowerCase() }).select('+passwordHash');
    if (!user || !(await user.checkPassword(password))) {
      return res.status(401).json({ message: 'Invalid email or password' });
    }
    res.json({ token: signToken(user), user });
  })
);

// POST /api/auth/logout  (token is blacklisted until it would have expired)
router.post(
  '/logout',
  auth,
  asyncHandler(async (req, res) => {
    const { jti, exp } = req.tokenPayload;
    await TokenBlacklist.updateOne({ jti }, { jti, expiresAt: new Date(exp * 1000) }, { upsert: true });
    res.json({ message: 'Logged out successfully' });
  })
);

// POST /api/auth/forgot-password
router.post(
  '/forgot-password',
  asyncHandler(async (req, res) => {
    const email = (req.body.email || '').toLowerCase();
    if (!EMAIL_RE.test(email)) return res.status(400).json({ message: 'Enter a valid email address' });

    const user = await User.findOne({ email });
    const response = { message: 'If that email is registered, a reset link has been sent.' };

    if (user) {
      const raw = crypto.randomBytes(32).toString('hex');
      user.resetPasswordToken = sha256(raw);
      user.resetPasswordExpires = new Date(Date.now() + 15 * 60 * 1000);
      await user.save({ validateBeforeSave: false });

      const link = `${process.env.CLIENT_URL}/reset-password/${raw}`;
      // TODO: plug in an email provider (Nodemailer/SendGrid). For now, log the link.
      console.log(`[FreshCart] Password reset link for ${email}: ${link}`);
      if (process.env.NODE_ENV !== 'production') response.devResetLink = link;
    }
    res.json(response);
  })
);

// POST /api/auth/reset-password/:token
router.post(
  '/reset-password/:token',
  asyncHandler(async (req, res) => {
    const { password } = req.body;
    const user = await User.findOne({
      resetPasswordToken: sha256(req.params.token),
      resetPasswordExpires: { $gt: new Date() },
    }).select('+passwordHash +resetPasswordToken +resetPasswordExpires');

    if (!user) return res.status(400).json({ message: 'Reset link is invalid or has expired' });

    const strength = await checkPasswordStrength({ password, email: user.email, name: user.name });
    if (!strength.valid) {
      return res.status(400).json({ message: 'Password is too weak', errors: { password: strength.feedback.join('. ') } });
    }

    await user.setPassword(password);
    user.resetPasswordToken = undefined;
    user.resetPasswordExpires = undefined;
    await user.save();
    res.json({ message: 'Password reset successful. You can now log in.' });
  })
);

module.exports = router;
