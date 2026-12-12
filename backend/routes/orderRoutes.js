import express from "express";
import { body, param } from "express-validator";
import { authenticate, authorize } from "../middleware/authMiddleware.js";
import {
  cancelOrder, createOrder, getHistory, getMyOrders, getOrder, trackOrder, updateOrderStatus
} from "../controllers/orderController.js";

const router = express.Router();
router.use(authenticate);

const validate = validations => async (req, res, next) => {
  await Promise.all(validations.map(validation => validation.run(req)));
  const errors = (await import("express-validator")).validationResult(req);
  if (!errors.isEmpty()) return res.status(400).json({ message: "Validation failed", errors: errors.array() });
  next();
};

router.post("/", validate([
  body("idempotencyKey").isString().isLength({ min: 8 }).withMessage("idempotencyKey is required"),
  body("products").isArray({ min: 1 }),
  body("paymentMethod").isIn(["COD", "Card", "UPI", "Wallet"]),
  body("deliveryAddress").isObject()
]), createOrder);

router.get("/my-orders", getMyOrders);
router.get("/history", getHistory);
router.get("/:id", validate([param("id").isMongoId()]), getOrder);
router.get("/:id/track", validate([param("id").isMongoId()]), trackOrder);
router.patch("/:id/cancel", validate([
  param("id").isMongoId(),
  body("reason").isString().trim().isLength({ min: 3, max: 500 })
]), cancelOrder);
router.patch("/:id/status", authorize("admin", "delivery"), validate([
  param("id").isMongoId(),
  body("status").isIn(["Confirmed", "Packed", "Out for Delivery", "Delivered", "Cancelled"])
]), updateOrderStatus);

export default router;
