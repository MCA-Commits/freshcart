import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';
import { cartApi } from '../api/client';
import { useAuth } from './AuthContext';

const EMPTY_CART = {
  items: [],
  itemCount: 0,
  appliedCoupon: null,
  couponNotice: null,
  hasStockIssues: false,
  pricing: {
    subtotal: 0,
    deliveryCharge: 0,
    discount: 0,
    total: 0,
    freeDeliveryThreshold: 500
  }
};

const CartContext = createContext(null);

export function CartProvider({ children }) {
  const { user } = useAuth();
  const [cart, setCart] = useState(EMPTY_CART);
  const [loading, setLoading] = useState(false);
  const [feedback, setFeedback] = useState({ type: '', message: '' });

  const refreshCart = useCallback(async () => {
    if (!user) {
      setCart(EMPTY_CART);
      return EMPTY_CART;
    }

    setLoading(true);
    try {
      const data = await cartApi.getCart();
      setCart(data.cart);
      return data.cart;
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    refreshCart().catch((error) => {
      setFeedback({ type: 'danger', message: error.message });
    });
  }, [refreshCart]);

  const clearFeedback = useCallback(() => setFeedback({ type: '', message: '' }), []);

  const addToCart = async (productId, quantity = 1) => {
    const data = await cartApi.addItem(productId, quantity);
    setCart(data.cart);
    setFeedback({ type: 'success', message: data.message });
    return data.cart;
  };

  const updateQuantity = async (productId, quantity) => {
    const data = await cartApi.updateQuantity(productId, quantity);
    setCart(data.cart);
    return data.cart;
  };

  const removeItem = async (productId) => {
    const data = await cartApi.removeItem(productId);
    setCart(data.cart);
    setFeedback({ type: 'info', message: data.message });
    return data.cart;
  };

  const clearCart = async () => {
    const data = await cartApi.clearCart();
    setCart(data.cart);
    setFeedback({ type: 'info', message: data.message });
    return data.cart;
  };

  const applyCoupon = async (code) => {
    const data = await cartApi.applyCoupon(code);
    setCart(data.cart);
    setFeedback({ type: 'success', message: data.message });
    return data.cart;
  };

  const removeCoupon = async () => {
    const data = await cartApi.removeCoupon();
    setCart(data.cart);
    setFeedback({ type: 'info', message: data.message });
    return data.cart;
  };

  const resetLocalCart = () => {
    setCart(EMPTY_CART);
  };

  return (
    <CartContext.Provider
      value={{
        cart,
        loading,
        feedback,
        clearFeedback,
        refreshCart,
        addToCart,
        updateQuantity,
        removeItem,
        clearCart,
        applyCoupon,
        removeCoupon,
        resetLocalCart
      }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const ctx = useContext(CartContext);
  if (!ctx) {
    throw new Error('useCart must be used inside CartProvider');
  }
  return ctx;
}
