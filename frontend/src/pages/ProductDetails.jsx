import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import ProductCard from "../components/ProductCard";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import productService from "../services/productService";
import formatPrice from "../utils/currency";
import "../styles.css";

const placeholderImage = "https://placehold.co/1000x800/f0f5ef/55715d?text=FreshCart";

function ProductDetails() {
  const { id } = useParams();
  const { user } = useAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();

  const [product, setProduct] = useState(null);
  const [relatedProducts, setRelatedProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [cartError, setCartError] = useState("");
  const [adding, setAdding] = useState(false);
  const [added, setAdded] = useState(false);
  const [demoMode, setDemoMode] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    async function loadProduct() {
      setLoading(true);
      setError("");
      setCartError("");
      setAdded(false);

      try {
        const productResult = await productService.getProduct(id, controller.signal);
        const currentProduct = productResult.product;
        setDemoMode(productResult.demoMode);
        setProduct(currentProduct);
        const relatedResult = await productService.getProducts(
          { category: currentProduct.category, sort: "latest" },
          controller.signal,
        );
        setDemoMode(relatedResult.demoMode);
        setRelatedProducts(
          relatedResult.products
            .filter((item) => item._id !== currentProduct._id)
            .slice(0, 4),
        );
      } catch (requestError) {
        if (!controller.signal.aborted) setError(requestError.message);
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }

    loadProduct();
    return () => controller.abort();
  }, [id]);

  if (loading) {
    return (
      <div className="catalogue-module loading-state detail-loading" role="status">
        <div className="spinner-border text-success" aria-hidden="true" />
        <span>Loading product details...</span>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="container detail-error catalogue-module">
        <div className="alert alert-danger" role="alert">{error || "Product not found."}</div>
        <Link className="btn btn-success rounded-pill" to="/products">Back to catalogue</Link>
      </div>
    );
  }

  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const expired = product.expiryDate && new Date(product.expiryDate) < today;
  const inStock = product.isAvailable ?? (product.stock > 0 && !expired);
  const productId = product._id || product.id;

  const handleAddToCart = async () => {
    setCartError("");
    if (!user) {
      navigate("/login", {
        state: {
          from: `/products/${productId}`,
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
    } catch (err) {
      setCartError(err.message);
    } finally {
      setAdding(false);
    }
  };

  return (
    <div className="container product-detail-container catalogue-module">
      {demoMode && (
        <div className="alert alert-warning" role="status">
          Showing bundled sample product data because the product API is offline.
        </div>
      )}
      <nav aria-label="Breadcrumb" className="detail-breadcrumb">
        <Link to="/products">Catalogue</Link><span aria-hidden="true">/</span>
        <span>{product.category}</span><span aria-hidden="true">/</span>
        <span aria-current="page">{product.productName}</span>
      </nav>

      <section className="row g-5 product-detail">
        <div className="col-12 col-lg-6">
          <div className="detail-image-wrap">
            <img
              className="detail-image"
              src={product.image || placeholderImage}
              alt={product.productName}
              onError={(event) => {
                event.currentTarget.onerror = null;
                event.currentTarget.src = placeholderImage;
              }}
            />
            <span className={`stock-pill detail-stock ${inStock ? "stock-in" : "stock-out"}`}>
              {inStock ? "Available now" : expired ? "Past expiry date" : "Currently unavailable"}
            </span>
          </div>
        </div>
        <div className="col-12 col-lg-6 detail-copy">
          <span className="product-category">{product.category}</span>
          <h1>{product.productName}</h1>
          <p className="detail-description">{product.description}</p>
          <div className="detail-price">{formatPrice(product.price)}</div>
          <p className={`detail-availability ${inStock ? "text-success" : "text-danger"}`}>
            <span aria-hidden="true">{inStock ? "●" : "○"}</span>{" "}
            {inStock
              ? product.stock <= (product.lowStockThreshold ?? 5)
                ? `Low stock · ${product.stock} available`
                : `${product.stock} available`
              : expired
                ? "Expired and unavailable"
                : "Out of stock"}
          </p>
          <div className="inventory-details">
            <p><span>Pack size</span><strong>{product.unit || "1 unit"}</strong></p>
            {product.sku && <p><span>SKU</span><strong>{product.sku}</strong></p>}
            <p><span>Stock quantity</span><strong>{product.stock} units</strong></p>
            <p><span>Low-stock alert</span><strong>{product.lowStockThreshold ?? 5} units</strong></p>
            {product.expiryDate && (
              <p>
                <span>Best before</span>
                <strong>{new Date(product.expiryDate).toLocaleDateString()}</strong>
              </p>
            )}
          </div>
          {cartError && <div className="alert alert-danger py-2 small">{cartError}</div>}
          <div className="d-flex flex-wrap gap-2 align-items-center">
            <button
              type="button"
              className="btn btn-success btn-lg rounded-pill detail-cart-button"
              disabled={!inStock || adding}
              onClick={handleAddToCart}
            >
              {adding ? "Adding..." : added ? "Added to Cart ✓" : "Add to Cart"}
            </button>
            {added && (
              <Link to="/cart" className="btn btn-outline-success btn-lg rounded-pill">
                View Cart →
              </Link>
            )}
          </div>
          <div className="detail-perks mt-3">
            <span><span aria-hidden="true">🌱</span> Carefully selected</span>
            <span><span aria-hidden="true">🚚</span> Fresh to your door</span>
          </div>
        </div>
      </section>

      {relatedProducts.length > 0 && (
        <section className="related-section">
          <div className="section-heading">
            <div>
              <p className="eyebrow mb-1">More from {product.category}</p>
              <h2 className="h3 mb-0">You might also like</h2>
            </div>
            <Link className="btn btn-outline-success rounded-pill" to={`/products?category=${encodeURIComponent(product.category)}`}>
              View all
            </Link>
          </div>
          <div className="row row-cols-1 row-cols-sm-2 row-cols-xl-4 g-4">
            {relatedProducts.map((related) => (
              <div className="col" key={related._id}>
                <ProductCard product={related} />
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

export default ProductDetails;
