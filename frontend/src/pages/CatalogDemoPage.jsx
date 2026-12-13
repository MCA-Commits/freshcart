import React, { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { integrationApi } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

const PLACEHOLDER_IMG = 'https://placehold.co/300x220?text=FreshCart';

export default function CatalogDemoPage() {
  const { user } = useAuth();
  const { addToCart, feedback, clearFeedback } = useCart();
  const navigate = useNavigate();

  const [products, setProducts] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [addingId, setAddingId] = useState('');

  useEffect(() => {
    setLoading(true);
    integrationApi
      .getProducts({ q: searchTerm, category: selectedCategory })
      .then((res) => setProducts(res.products || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [searchTerm, selectedCategory]);

  const categories = useMemo(() => {
    const set = new Set(['All', 'Fruits', 'Vegetables', 'Dairy', 'Bakery', 'Staples']);
    products.forEach((p) => {
      if (p.category) set.add(p.category);
    });
    return Array.from(set);
  }, [products]);

  const handleAdd = async (product) => {
    setError('');
    clearFeedback();

    if (!user) {
      navigate('/login', {
        state: {
          from: '/',
          pendingCartItem: {
            productId: product.id,
            name: product.name,
            quantity: 1
          }
        }
      });
      return;
    }

    setAddingId(product.id);
    try {
      await addToCart(product.id, 1);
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
            Browse fresh groceries and add items to your cart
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
            placeholder="Search groceries..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <div className="col-md-8 d-flex flex-wrap gap-1">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              className={`btn btn-sm ${
                selectedCategory === cat ? 'btn-success' : 'btn-outline-secondary'
              }`}
              onClick={() => setSelectedCategory(cat)}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {feedback.message && (
        <div className={`alert alert-${feedback.type || 'info'} d-flex justify-content-between align-items-center`}>
          <span>{feedback.message}</span>
          <button type="button" className="btn-close btn-sm" onClick={clearFeedback} aria-label="Close" />
        </div>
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
            const inStock = product.isAvailable && product.stock > 0;
            return (
              <div key={product.id} className="col-md-4 col-lg-3">
                <div className="card h-100 shadow-sm">
                  <img
                    src={product.image || PLACEHOLDER_IMG}
                    className="card-img-top"
                    alt={product.name}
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
                        {inStock ? `In stock (${product.stock})` : 'Out of Stock'}
                      </span>
                    </div>
                    <h6 className="card-title mb-1">{product.name}</h6>
                    <div className="small text-muted mb-2">{product.unit}</div>
                    <div className="mt-auto d-flex justify-content-between align-items-center">
                      <span className="fw-bold">₹{Number(product.price).toFixed(2)}</span>
                      <button
                        type="button"
                        className="btn btn-sm btn-success"
                        disabled={!inStock || addingId === product.id}
                        onClick={() => handleAdd(product)}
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
