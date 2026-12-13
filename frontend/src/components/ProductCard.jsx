import { Link } from "react-router-dom";
import formatPrice from "../utils/currency";

const placeholderImage = "https://placehold.co/800x600/f0f5ef/55715d?text=FreshCart";

function ProductCard({ product }) {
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

  return (
    <article className="product-card h-100">
      <Link
        className="product-image-link"
        to={`/products/${product._id}`}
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
          <Link to={`/products/${product._id}`}>{product.productName}</Link>
        </h3>
        <div className="small text-muted">{product.unit || "1 unit"}</div>
        <div className="product-card-bottom">
          <span className="product-price">{formatPrice(product.price)}</span>
          <Link
            className="quick-view"
            to={`/products/${product._id}`}
            aria-label={`View details for ${product.productName}`}
          >
            View <span aria-hidden="true">→</span>
          </Link>
        </div>
      </div>
    </article>
  );
}

export default ProductCard;
