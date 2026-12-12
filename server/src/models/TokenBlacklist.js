const mongoose = require('mongoose');

// Stores logged-out JWT ids until the token would have expired anyway.
const schema = new mongoose.Schema({
  jti: { type: String, required: true, unique: true },
  expiresAt: { type: Date, required: true },
});

// MongoDB removes the document automatically once expiresAt is reached.
schema.index({ expiresAt: 1 }, { expireAfterSeconds: 0 });

module.exports = mongoose.model('TokenBlacklist', schema);
