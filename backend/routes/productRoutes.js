const express = require("express");
const {
  createProduct,
  deleteProduct,
  getProduct,
  getProductsByCategory,
  listProducts,
  searchProducts,
  updateProduct,
} = require("../controllers/productController");

const router = express.Router();

router.get("/", listProducts);
router.get("/search", searchProducts);
router.get("/category/:category", getProductsByCategory);
router.get("/:id", getProduct);
router.post("/", createProduct);
router.put("/:id", updateProduct);
router.delete("/:id", deleteProduct);

module.exports = router;
