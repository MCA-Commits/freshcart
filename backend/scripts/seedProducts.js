require("dotenv").config();

const connectDB = require("../config/db");
const Product = require("../models/Product");
const products = require("../data/products");

async function seedProducts() {
  try {
    await connectDB();
    const operations = products.map((product) => ({
      updateOne: {
        filter: { productName: product.productName, category: product.category },
        update: { $set: product },
        upsert: true,
      },
    }));

    const result = await Product.bulkWrite(operations);
    console.log(
      `Sample catalogue ready (${result.upsertedCount} added, ${result.modifiedCount} updated).`,
    );
  } catch (error) {
    console.error("Unable to seed products:", error.message);
    process.exitCode = 1;
  } finally {
    const mongoose = require("mongoose");
    await mongoose.disconnect();
  }
}

seedProducts();
