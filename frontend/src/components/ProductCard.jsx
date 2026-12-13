import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import formatPrice from "../utils/currency";

const placeholderImage = "https://placehold.co/800x600/f0f5ef/55715d?text=FreshCart";

function ProductCard({ product }) {
  const { user } = useAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();
  const [adding, setAdding] = useState(false);
  const [added, setAdded] = useState(false);
  const [cardError, setCardError] = useState("");

  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const expired = product.expiryDate && new Date(product.expiryDate) < today;
  const inStock = product.isAvailable ?? (product.stock > 0 && !expired);
  const lowStockThreshold = product.lowStockThreshold ?? 5;
  const stockLabel = inStock
    ? product.stock <= lowStockThreshold
      ? `${product.stock} left · low stock`
      : `${product.stock} in stock`
    : expired
      ? "Expired"
      : "Out of stock";

  const productId = product._id || product.id;

  const handleAddToCart = async () => {
    setCardError("");
    if (!user) {
      navigate("/login", {
        state: {
          from: "/products",
          pendingCartItem: {
            productId,
            name: product.productName,
            quantity: 1,
          },
        },
      });
      return;
    }

    setAdding(true);
    try {
      await addToCart(productId, 1);
      setAdded(true);
      window.setTimeout(() => setAdded(false), 1800);
    } catch (err) {
      setCardError(err.message);
    } finally {
      setAdding(false);
    }
  };

  return (
    <article className="product-card h-100">
      <Link
        className="product-image-link"
        to={`/products/${productId}`}
        aria-label={`View ${product.productName}`}
      >
        <img
          className="product-card-image"
          src={product.image || placeholderImage}
          alt={product.productName}
          loading="lazy"
          onError={(event) => {
            event.currentTarget.onerror = null;
            event.currentTarget.src = placeholderImage;
          }}
        />
        <span className={`stock-pill ${inStock ? "stock-in" : "stock-out"}`}>
          {stockLabel}
        </span>
      </Link>
      <div className="product-card-body">
        <span className="product-category">{product.category}</span>
        <h3 className="product-card-title">
          <Link to={`/products/${productId}`}>{product.productName}</Link>
        </h3>
        <div className="small text-muted">{product.unit || "1 unit"}</div>
        {cardError && <div className="text-danger small mt-1">{cardError}</div>}
        <div className="product-card-bottom">
          <span className="product-price">{formatPrice(product.price)}</span>
          <div className="d-flex align-items-center gap-2">
            <button
              type="button"
              className="btn btn-sm btn-success rounded-pill px-3"
              disabled={!inStock || adding}
              onClick={handleAddToCart}
            >
              {!inStock
                ? "Sold out"
                : adding
                  ? "Adding..."
                  : added
                    ? "Added ✓"
                    : "Add to Cart"}
            </button>
            <Link
              className="quick-view"
              to={`/products/${productId}`}
              aria-label={`View details for ${product.productName}`}
            >
              View <span aria-hidden="true">→</span>
            </Link>
          </div>
        </div>
      </div>
    </article>
  );
}

export default ProductCard;
