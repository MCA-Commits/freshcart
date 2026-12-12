import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { integrationApi } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export default function CatalogDemoPage() {
  const { user } = useAuth();
  const { addToCart, feedback, clearFeedback } = useCart();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [addingId, setAddingId] = useState('');

  useEffect(() => {
    integrationApi
      .getProducts()
      .then((res) => setProducts(res.products || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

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
      <div className="d-flex justify-content-between align-items-center mb-3">
        <div>
          <h2 className="mb-0">Grocery Catalogue</h2>
          <small className="text-muted">
            Standalone integration view to add products to your shopping cart
          </small>
        </div>
        <Link to="/cart" className="btn btn-outline-success">
          Go to Cart
        </Link>
      </div>

      {!user && (
        <div className="alert alert-info">
          <Link to="/login">Sign in</Link> with the seeded customer account to add items to your
          cart and test checkout.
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
      ) : (
        <div className="row g-3">
          {products.map((product) => (
            <div key={product.id} className="col-md-4 col-lg-3">
              <div className="card h-100 shadow-sm">
                <img
                  src={product.image || 'https://placehold.co/300x220?text=Grocery'}
                  className="card-img-top"
                  alt={product.name}
                  style={{ height: '160px', objectFit: 'cover' }}
                />
                <div className="card-body d-flex flex-column">
                  <div className="small text-muted">{product.category}</div>
                  <h6 className="card-title mb-1">{product.name}</h6>
                  <div className="small text-muted mb-2">{product.unit}</div>
                  <div className="mt-auto d-flex justify-content-between align-items-center">
                    <span className="fw-bold">₹{Number(product.price).toFixed(2)}</span>
                    <button
                      type="button"
                      className="btn btn-sm btn-success"
                      disabled={!user || !product.isAvailable || product.stock <= 0 || addingId === product.id}
                      onClick={() => handleAdd(product.id)}
                    >
                      {product.stock <= 0
                        ? 'Out of Stock'
                        : addingId === product.id
                          ? 'Adding...'
                          : 'Add to Cart'}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
