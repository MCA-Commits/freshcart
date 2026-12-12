import mongoose from "mongoose";

const productSchema = new mongoose.Schema({
  name: { type: String, required: true },
  image: { type: String, default: "" },
  price: { type: Number, required: true, min: 0 },
  stock: { type: Number, required: true, min: 0, default: 0 },
  available: { type: Boolean, default: true }
}, { timestamps: true });

export default mongoose.models.Product || mongoose.model("Product", productSchema);
