const mongoose = require("mongoose");

const categories = [
  "Fruits",
  "Vegetables",
  "Dairy",
  "Bakery",
  "Beverages",
  "Snacks",
];

const productSchema = new mongoose.Schema(
  {
    productName: {
      type: String,
      required: [true, "Product name is required."],
      trim: true,
      maxlength: [120, "Product name must be 120 characters or fewer."],
    },
    category: {
      type: String,
      required: [true, "Category is required."],
      enum: categories,
    },
    description: {
      type: String,
      required: [true, "Description is required."],
      trim: true,
      maxlength: [2000, "Description must be 2000 characters or fewer."],
    },
    price: {
      type: Number,
      required: [true, "Price is required."],
      min: [0, "Price cannot be negative."],
    },
    stock: {
      type: Number,
      required: [true, "Stock quantity is required."],
      min: [0, "Stock cannot be negative."],
      validate: {
        validator: Number.isInteger,
        message: "Stock must be a whole number.",
      },
    },
    image: {
      type: String,
      trim: true,
      default: "",
      maxlength: [2048, "Image URL must be 2048 characters or fewer."],
    },
  },
  { timestamps: { createdAt: true, updatedAt: false } },
);

productSchema.index({ productName: "text", category: "text" });

module.exports = mongoose.model("Product", productSchema);
