import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { integrationApi } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

const CATEGORIES = ['All', 'Fruits', 'Vegetables', 'Dairy', 'Bakery', 'Beverages', 'Snacks'];
const PLACEHOLDER_IMG = 'https://placehold.co/800x600/f0f5ef/55715d?text=FreshCart';

export default function CatalogDemoPage() {
  const { user } = useAuth();
  const { addToCart, feedback, clearFeedback } = useCart();
  const [products, setProducts] = useState([]);
  const [category, setCategory] = useState('All');
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [addingId, setAddingId] = useState('');

  useEffect(() => {
    setLoading(true);
    integrationApi
      .getProducts({ q: searchTerm, category })
      .then((res) => setProducts(res.products || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [category, searchTerm]);

  const handleAdd = async (productId) => {
    setError('');
    clearFeedback();
    setAddingId(productId);
    try {
      await addToCart(productId, 1);
    } catch (err) {
      setError(err.message);
    } finally {
      setAddingId('');
    }
  };

  return (
    <div className="container pb-5">
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">
        <div>
          <h2 className="mb-0">Grocery Catalogue</h2>
          <small className="text-muted">
            FreshCart product catalogue integrated with Shopping Cart & Checkout
          </small>
        </div>
        <Link to="/cart" className="btn btn-outline-success">
          Go to Cart
        </Link>
      </div>

      <div className="row g-2 align-items-center mb-3">
        <div className="col-md-4">
          <input
            type="search"
            className="form-control"
            placeholder="Search groceries (e.g. Apples, Milk)..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <div className="col-md-8 d-flex flex-wrap gap-1">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              type="button"
              className={`btn btn-sm ${
                category === cat ? 'btn-success' : 'btn-outline-secondary'
              }`}
              onClick={() => setCategory(cat)}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {!user && (
        <div className="alert alert-info">
          <Link to="/login">Sign in</Link> (demo: <code>customer@freshcart.local</code> /{' '}
          <code>FreshCart@123</code>) to add items to your cart and test checkout.
        </div>
      )}

      {feedback.message && (
        <div className={`alert alert-${feedback.type || 'info'}`}>{feedback.message}</div>
      )}
      {error && <div className="alert alert-danger">{error}</div>}

      {loading ? (
        <div className="text-center py-5">
          <div className="spinner-border text-success" role="status" />
        </div>
      ) : products.length === 0 ? (
        <div className="alert alert-light border">No matching products found.</div>
      ) : (
        <div className="row g-3">
          {products.map((product) => {
            const title = product.productName || product.name;
            const inStock = product.isAvailable && product.stock > 0;
            return (
              <div key={product.id} className="col-md-4 col-lg-3">
                <div className="card h-100 shadow-sm">
                  <img
                    src={product.image || PLACEHOLDER_IMG}
                    className="card-img-top"
                    alt={title}
                    style={{ height: '160px', objectFit: 'cover' }}
                    onError={(e) => {
                      e.currentTarget.onerror = null;
                      e.currentTarget.src = PLACEHOLDER_IMG;
                    }}
                  />
                  <div className="card-body d-flex flex-column">
                    <div className="d-flex justify-content-between align-items-center mb-1">
                      <span className="small text-muted">{product.category}</span>
                      <span className={`badge ${inStock ? 'bg-success-subtle text-success' : 'bg-secondary'}`}>
                        {inStock ? `In stock (${product.stock})` : 'Sold out'}
                      </span>
                    </div>
                    <h6 className="card-title mb-1">{title}</h6>
                    <p className="small text-muted mb-2">{product.description}</p>
                    <div className="mt-auto d-flex justify-content-between align-items-center">
                      <span className="fw-bold">${Number(product.price).toFixed(2)}</span>
                      <button
                        type="button"
                        className="btn btn-sm btn-success"
                        disabled={!user || !inStock || addingId === product.id}
                        onClick={() => handleAdd(product.id)}
                      >
                        {!inStock
                          ? 'Out of Stock'
                          : addingId === product.id
                            ? 'Adding...'
                            : 'Add to Cart'}
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
