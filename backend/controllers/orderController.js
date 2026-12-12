import mongoose from "mongoose";
import Order from "../models/Order.js";
import Product from "../models/Product.js";
import { generateOrderId } from "../utils/generateOrderId.js";

const transitions = {
  Pending: ["Confirmed", "Cancelled"],
  Confirmed: ["Packed", "Cancelled"],
  Packed: ["Out for Delivery"],
  "Out for Delivery": ["Delivered"],
  Delivered: [],
  Cancelled: []
};

function roundMoney(value) {
  return Math.round((value + Number.EPSILON) * 100) / 100;
}

function authenticatedUserId(req) {
  return req.user.id || req.user.userId || req.user._id;
}

function ownership(req, order) {
  const isStaff = ["admin", "delivery"].includes(req.user.role);
  if (!isStaff && order.userId.toString() !== authenticatedUserId(req)) {
    const error = new Error("You are not allowed to access this order");
    error.statusCode = 403;
    throw error;
  }
}

export async function createOrder(req, res, next) {
  const session = await mongoose.startSession();
  try {
    let order;
    await session.withTransaction(async () => {
      if (!req.body.idempotencyKey) {
        const error = new Error("idempotencyKey is required");
        error.statusCode = 400;
        throw error;
      }

      const existing = await Order.findOne({ idempotencyKey: req.body.idempotencyKey }).session(session);
      if (existing) {
        if (existing.userId.toString() !== authenticatedUserId(req)) {
          const error = new Error("Idempotency key belongs to another order");
          error.statusCode = 409;
          throw error;
        }
        order = existing;
        return;
      }

      if (!Array.isArray(req.body.products) || req.body.products.length === 0) {
        const error = new Error("At least one product is required");
        error.statusCode = 400;
        throw error;
      }

      const productIds = req.body.products.map(item => item.productId);
      const products = await Product.find({ _id: { $in: productIds } }).session(session);
      const productMap = new Map(products.map(product => [product._id.toString(), product]));
      const orderProducts = [];

      for (const item of req.body.products) {
        if (!Number.isInteger(item.quantity) || item.quantity < 1) {
          const error = new Error("Quantity must be a positive whole number");
          error.statusCode = 400;
          throw error;
        }
        const product = productMap.get(item.productId);
        if (!product || !product.available) {
          const error = new Error(`Product ${item.productId} is unavailable`);
          error.statusCode = 400;
          throw error;
        }
        if (product.stock < item.quantity) {
          const error = new Error(`Insufficient stock for ${product.name}`);
          error.statusCode = 409;
          throw error;
        }

        orderProducts.push({
          productId: product._id,
          productName: product.name,
          productImage: product.image,
          quantity: item.quantity,
          price: product.price,
          subtotal: roundMoney(product.price * item.quantity)
        });
      }

      const subtotal = roundMoney(orderProducts.reduce((sum, item) => sum + item.subtotal, 0));
      const deliveryCharge = roundMoney(req.body.deliveryCharge || 0);
      const discount = roundMoney(req.body.discount || 0);
      const totalAmount = roundMoney(subtotal + deliveryCharge - discount);

      for (const item of orderProducts) {
        const result = await Product.updateOne(
          { _id: item.productId, stock: { $gte: item.quantity }, available: true },
          { $inc: { stock: -item.quantity } },
          { session }
        );
        if (result.modifiedCount !== 1) {
          const error = new Error("Stock changed while processing the order");
          error.statusCode = 409;
          throw error;
        }
      }

      const estimatedDeliveryDate = new Date();
      estimatedDeliveryDate.setDate(estimatedDeliveryDate.getDate() + 3);

      [order] = await Order.create([{
        idempotencyKey: req.body.idempotencyKey,
        orderId: await generateOrderId(session),
        userId: authenticatedUserId(req),
        products: orderProducts,
        deliveryAddress: req.body.deliveryAddress,
        subtotal,
        deliveryCharge,
        discount,
        totalAmount,
        paymentMethod: req.body.paymentMethod,
        paymentStatus: req.body.paymentMethod === "COD" ? "Pending" : "Pending",
        estimatedDeliveryDate,
        statusHistory: [{ status: "Pending", updatedAt: new Date(), description: "Order placed", updatedBy: authenticatedUserId(req) }]
      }], { session });
    });

    res.status(201).json(order);
  } catch (error) {
    next(error);
  } finally {
    await session.endSession();
  }
}

export async function getMyOrders(req, res, next) {
  try {
    const page = Math.max(parseInt(req.query.page, 10) || 1, 1);
    const limit = Math.min(Math.max(parseInt(req.query.limit, 10) || 10, 1), 50);
    const filter = { userId: authenticatedUserId(req) };
    if (req.query.status) filter.orderStatus = req.query.status;
    if (req.query.orderId) filter.orderId = new RegExp(req.query.orderId.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i");

    const [orders, total] = await Promise.all([
      Order.find(filter).sort({ createdAt: -1 }).skip((page - 1) * limit).limit(limit),
      Order.countDocuments(filter)
    ]);
    res.json({ orders, pagination: { page, limit, total, pages: Math.ceil(total / limit) } });
  } catch (error) {
    next(error);
  }
}

export async function getHistory(req, res, next) {
  try {
    req.query.status = undefined;
    const page = Math.max(parseInt(req.query.page, 10) || 1, 1);
    const limit = Math.min(Math.max(parseInt(req.query.limit, 10) || 10, 1), 50);
    const filter = ["admin", "delivery"].includes(req.user.role)
      ? {}
      : { userId: authenticatedUserId(req) };
    const [orders, total] = await Promise.all([
      Order.find(filter).sort({ createdAt: -1 }).skip((page - 1) * limit).limit(limit),
      Order.countDocuments(filter)
    ]);
    res.json({ orders, pagination: { page, limit, total, pages: Math.ceil(total / limit) } });
  } catch (error) {
    next(error);
  }
}

export async function getOrder(req, res, next) {
  try {
    const order = await Order.findById(req.params.id).populate("userId", "name email phone");
    if (!order) return res.status(404).json({ message: "Order not found" });
    ownership(req, order);
    res.json(order);
  } catch (error) {
    next(error);
  }
}

export async function trackOrder(req, res, next) {
  try {
    const order = await Order.findById(req.params.id);
    if (!order) return res.status(404).json({ message: "Order not found" });
    ownership(req, order);
    res.json({
      orderId: order.orderId,
      currentStatus: order.orderStatus,
      estimatedDeliveryDate: order.estimatedDeliveryDate,
      statusHistory: order.statusHistory
    });
  } catch (error) {
    next(error);
  }
}

export async function cancelOrder(req, res, next) {
  const session = await mongoose.startSession();
  try {
    let updated;
    await session.withTransaction(async () => {
      const order = await Order.findById(req.params.id).session(session);
      if (!order) {
        const error = new Error("Order not found");
        error.statusCode = 404;
        throw error;
      }
      ownership(req, order);
      if (!req.body.reason?.trim()) {
        const error = new Error("Cancellation reason is required");
        error.statusCode = 400;
        throw error;
      }
      if (!["Pending", "Confirmed"].includes(order.orderStatus)) {
        const error = new Error("This order can no longer be cancelled");
        error.statusCode = 409;
        throw error;
      }

      for (const item of order.products) {
        await Product.updateOne({ _id: item.productId }, { $inc: { stock: item.quantity } }, { session });
      }
      order.orderStatus = "Cancelled";
      order.cancellationReason = req.body.reason.trim();
      order.cancellationTime = new Date();
      order.statusHistory.push({
        status: "Cancelled",
        updatedAt: new Date(),
        description: `Cancelled: ${order.cancellationReason}`,
        updatedBy: authenticatedUserId(req)
      });
      updated = await order.save({ session });
    });
    res.json(updated);
  } catch (error) {
    next(error);
  } finally {
    await session.endSession();
  }
}

export async function updateOrderStatus(req, res, next) {
  try {
    const order = await Order.findById(req.params.id);
    if (!order) return res.status(404).json({ message: "Order not found" });
    const nextStatus = req.body.status;
    if (!transitions[order.orderStatus]?.includes(nextStatus)) {
      return res.status(409).json({ message: `Cannot change status from ${order.orderStatus} to ${nextStatus}` });
    }
    order.orderStatus = nextStatus;
    order.statusHistory.push({
      status: nextStatus,
      updatedAt: new Date(),
      description: req.body.description?.trim() || `Status changed to ${nextStatus}`,
      updatedBy: authenticatedUserId(req)
    });
    await order.save();
    res.json(order);
  } catch (error) {
    next(error);
  }
}
