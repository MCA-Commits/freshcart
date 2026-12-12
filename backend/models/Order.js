import mongoose from "mongoose";

const statusHistorySchema = new mongoose.Schema({
  status: { type: String, enum: ["Pending", "Confirmed", "Packed", "Out for Delivery", "Delivered", "Cancelled"], required: true },
  updatedAt: { type: Date, default: Date.now },
  description: { type: String, required: true },
  updatedBy: { type: mongoose.Schema.Types.ObjectId, ref: "User" }
}, { _id: false });

const orderProductSchema = new mongoose.Schema({
  productId: { type: mongoose.Schema.Types.ObjectId, ref: "Product", required: true },
  productName: { type: String, required: true },
  productImage: { type: String, default: "" },
  quantity: { type: Number, required: true, min: 1 },
  price: { type: Number, required: true, min: 0 },
  subtotal: { type: Number, required: true, min: 0 }
}, { _id: false });

const orderSchema = new mongoose.Schema({
  idempotencyKey: { type: String, unique: true, index: true, sparse: true },
  orderId: { type: String, required: true, unique: true, index: true },
  userId: { type: mongoose.Schema.Types.ObjectId, ref: "User", required: true, index: true },
  products: { type: [orderProductSchema], required: true, validate: value => value.length > 0 },
  deliveryAddress: {
    name: { type: String, required: true },
    phone: { type: String, required: true },
    line1: { type: String, required: true },
    line2: String,
    city: { type: String, required: true },
    state: { type: String, required: true },
    postalCode: { type: String, required: true }
  },
  subtotal: { type: Number, required: true, min: 0 },
  deliveryCharge: { type: Number, required: true, min: 0, default: 0 },
  discount: { type: Number, required: true, min: 0, default: 0 },
  totalAmount: { type: Number, required: true, min: 0 },
  paymentMethod: { type: String, enum: ["COD", "Card", "UPI", "Wallet"], required: true },
  paymentStatus: { type: String, enum: ["Pending", "Paid", "Refunded", "Failed"], default: "Pending" },
  orderStatus: { type: String, enum: ["Pending", "Confirmed", "Packed", "Out for Delivery", "Delivered", "Cancelled"], default: "Pending", index: true },
  estimatedDeliveryDate: { type: Date },
  cancellationReason: { type: String, trim: true },
  cancellationTime: { type: Date },
  statusHistory: { type: [statusHistorySchema], default: [] }
}, { timestamps: true });

orderSchema.index({ userId: 1, createdAt: -1 });

export default mongoose.model("Order", orderSchema);
