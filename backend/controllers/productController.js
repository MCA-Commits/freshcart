const mongoose = require("mongoose");
const Product = require("../models/Product");

const sortOptions = {
  "price-asc": { price: 1 },
  "price-desc": { price: -1 },
  "name-asc": { productName: 1 },
  "name-desc": { productName: -1 },
  latest: { createdAt: -1 },
};

function escapeRegex(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function buildProductFilter(query) {
  const filter = {};
  const searchTerm = query.q || query.search;

  if (searchTerm) {
    const expression = new RegExp(escapeRegex(searchTerm.trim()), "i");
    filter.$or = [{ productName: expression }, { category: expression }];
  }

  if (query.category) {
    filter.category = query.category;
  }

  if (query.minPrice !== undefined || query.maxPrice !== undefined) {
    filter.price = {};

    if (query.minPrice !== undefined) {
      filter.price.$gte = Number(query.minPrice);
    }

    if (query.maxPrice !== undefined) {
      filter.price.$lte = Number(query.maxPrice);
    }
  }

  if (query.availability === "available") {
    filter.stock = { $gt: 0 };
  } else if (query.availability === "unavailable") {
    filter.stock = 0;
  }

  return filter;
}

function validateListQuery(query) {
  for (const key of ["minPrice", "maxPrice"]) {
    if (query[key] !== undefined && (!Number.isFinite(Number(query[key])) || Number(query[key]) < 0)) {
      return `The ${key} filter must be a non-negative number.`;
    }
  }

  if (
    query.minPrice !== undefined &&
    query.maxPrice !== undefined &&
    Number(query.minPrice) > Number(query.maxPrice)
  ) {
    return "Minimum price cannot be greater than maximum price.";
  }

  if (query.sort && !Object.prototype.hasOwnProperty.call(sortOptions, query.sort)) {
    return "Unsupported sort option.";
  }

  if (
    query.availability &&
    !["available", "unavailable"].includes(query.availability)
  ) {
    return "Availability must be available or unavailable.";
  }

  return null;
}

async function listProducts(req, res, next) {
  const queryError = validateListQuery(req.query);
  if (queryError) {
    return res.status(400).json({ message: queryError });
  }

  try {
    const products = await Product.find(buildProductFilter(req.query))
      .sort(sortOptions[req.query.sort] || { createdAt: -1 })
      .lean();

    return res.json(products);
  } catch (error) {
    return next(error);
  }
}

async function getProduct(req, res, next) {
  if (!mongoose.isValidObjectId(req.params.id)) {
    return res.status(400).json({ message: "Invalid product ID." });
  }

  try {
    const product = await Product.findById(req.params.id).lean();
    if (!product) {
      return res.status(404).json({ message: "Product not found." });
    }

    return res.json(product);
  } catch (error) {
    return next(error);
  }
}

async function searchProducts(req, res, next) {
  const term = (req.query.q || req.query.query || "").trim();
  if (!term) {
    return res.status(400).json({ message: "Provide a search term in q or query." });
  }

  try {
    const expression = new RegExp(escapeRegex(term), "i");
    const products = await Product.find({
      $or: [{ productName: expression }, { category: expression }],
    })
      .sort({ productName: 1 })
      .lean();

    return res.json(products);
  } catch (error) {
    return next(error);
  }
}

async function getProductsByCategory(req, res, next) {
  try {
    const products = await Product.find({
      category: new RegExp(`^${escapeRegex(req.params.category)}$`, "i"),
    })
      .sort({ productName: 1 })
      .lean();

    return res.json(products);
  } catch (error) {
    return next(error);
  }
}

async function createProduct(req, res, next) {
  try {
    const product = await Product.create(req.body);
    return res.status(201).json(product);
  } catch (error) {
    if (error.name === "ValidationError" || error.name === "CastError") {
      return res.status(400).json({ message: error.message });
    }
    return next(error);
  }
}

async function updateProduct(req, res, next) {
  if (!mongoose.isValidObjectId(req.params.id)) {
    return res.status(400).json({ message: "Invalid product ID." });
  }

  try {
    const product = await Product.findByIdAndUpdate(req.params.id, req.body, {
      new: true,
      runValidators: true,
    });

    if (!product) {
      return res.status(404).json({ message: "Product not found." });
    }

    return res.json(product);
  } catch (error) {
    if (error.name === "ValidationError" || error.name === "CastError") {
      return res.status(400).json({ message: error.message });
    }
    return next(error);
  }
}

async function deleteProduct(req, res, next) {
  if (!mongoose.isValidObjectId(req.params.id)) {
    return res.status(400).json({ message: "Invalid product ID." });
  }

  try {
    const product = await Product.findByIdAndDelete(req.params.id);
    if (!product) {
      return res.status(404).json({ message: "Product not found." });
    }

    return res.json({ message: "Product deleted successfully." });
  } catch (error) {
    return next(error);
  }
}

module.exports = {
  createProduct,
  deleteProduct,
  getProduct,
  getProductsByCategory,
  listProducts,
  searchProducts,
  updateProduct,
};
