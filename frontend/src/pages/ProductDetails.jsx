import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import ProductCard from "../components/ProductCard";
import productService from "../services/productService";

const placeholderImage = "https://placehold.co/1000x800/f0f5ef/55715d?text=FreshCart";

function ProductDetails() {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [relatedProducts, setRelatedProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [added, setAdded] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    async function loadProduct() {
      setLoading(true);
      setError("");
      setAdded(false);

      try {
        const currentProduct = await productService.getProduct(id, controller.signal);
        setProduct(currentProduct);
        const matches = await productService.getProducts(
          { category: currentProduct.category, sort: "latest" },
          controller.signal,
        );
        setRelatedProducts(matches.filter((item) => item._id !== currentProduct._id).slice(0, 4));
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
      <div className="loading-state detail-loading" role="status">
        <div className="spinner-border text-success" aria-hidden="true" />
        <span>Loading product details...</span>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="container detail-error">
        <div className="alert alert-danger" role="alert">{error || "Product not found."}</div>
        <Link className="btn btn-success rounded-pill" to="/">Back to catalogue</Link>
      </div>
    );
  }

  const inStock = product.stock > 0;

  return (
    <div className="container product-detail-container">
      <nav aria-label="Breadcrumb" className="detail-breadcrumb">
        <Link to="/">Catalogue</Link><span aria-hidden="true">/</span>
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
              {inStock ? "Available now" : "Currently unavailable"}
            </span>
          </div>
        </div>
        <div className="col-12 col-lg-6 detail-copy">
          <span className="product-category">{product.category}</span>
          <h1>{product.productName}</h1>
          <p className="detail-description">{product.description}</p>
          <div className="detail-price">${Number(product.price).toFixed(2)}</div>
          <p className={`detail-availability ${inStock ? "text-success" : "text-danger"}`}>
            <span aria-hidden="true">{inStock ? "●" : "○"}</span>{" "}
            {inStock ? `${product.stock} available` : "Out of stock"}
          </p>
          <button
            type="button"
            className="btn btn-success btn-lg rounded-pill detail-cart-button"
            disabled={!inStock}
            onClick={() => setAdded(true)}
          >
            {added ? "Added to Cart ✓" : "Add to Cart"}
          </button>
          <p className="cart-note">Cart preview only — checkout is not enabled in this module.</p>
          <div className="detail-perks">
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
            <Link className="btn btn-outline-success rounded-pill" to={`/?category=${encodeURIComponent(product.category)}`}>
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
