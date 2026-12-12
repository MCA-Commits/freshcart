const express = require('express');
const asyncHandler = require('../utils/asyncHandler');
const { validateAddress } = require('../utils/pyService');

const router = express.Router();
const FIELDS = ['label', 'fullName', 'phone', 'line1', 'line2', 'city', 'state', 'pincode', 'isDefault'];
const pick = (body) => Object.fromEntries(FIELDS.filter((k) => body[k] !== undefined).map((k) => [k, body[k]]));

async function check(res, data) {
  const result = await validateAddress(data);
  if (!result.valid) {
    res.status(400).json({ message: 'Invalid address', errors: result.errors });
    return false;
  }
  return true;
}

const clearDefaults = (user) => user.addresses.forEach((a) => (a.isDefault = false));

// GET /api/users/me/addresses
router.get('/', (req, res) => res.json({ addresses: req.user.addresses }));

// POST /api/users/me/addresses
router.post(
  '/',
  asyncHandler(async (req, res) => {
    const data = pick(req.body);
    if (!(await check(res, data))) return;

    const makeDefault = data.isDefault || req.user.addresses.length === 0;
    if (makeDefault) clearDefaults(req.user);
    req.user.addresses.push({ ...data, isDefault: makeDefault });
    await req.user.save();
    res.status(201).json({ addresses: req.user.addresses });
  })
);

// PUT /api/users/me/addresses/:id
router.put(
  '/:id',
  asyncHandler(async (req, res) => {
    const address = req.user.addresses.id(req.params.id);
    if (!address) return res.status(404).json({ message: 'Address not found' });

    const data = pick(req.body);
    if (!(await check(res, { ...address.toObject(), ...data }))) return;

    if (data.isDefault) clearDefaults(req.user);
    if (data.isDefault === false && address.isDefault) delete data.isDefault; // keep exactly one default
    address.set(data);
    await req.user.save();
    res.json({ addresses: req.user.addresses });
  })
);

// PATCH /api/users/me/addresses/:id/default
router.patch(
  '/:id/default',
  asyncHandler(async (req, res) => {
    const address = req.user.addresses.id(req.params.id);
    if (!address) return res.status(404).json({ message: 'Address not found' });
    clearDefaults(req.user);
    address.isDefault = true;
    await req.user.save();
    res.json({ addresses: req.user.addresses });
  })
);

// DELETE /api/users/me/addresses/:id
router.delete(
  '/:id',
  asyncHandler(async (req, res) => {
    const address = req.user.addresses.id(req.params.id);
    if (!address) return res.status(404).json({ message: 'Address not found' });

    const wasDefault = address.isDefault;
    address.deleteOne();
    if (wasDefault && req.user.addresses.length) req.user.addresses[0].isDefault = true;
    await req.user.save();
    res.json({ addresses: req.user.addresses });
  })
);

module.exports = router;
