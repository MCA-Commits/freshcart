export interface Product {
  id: string;
  sku: string;
  name: string;
  description: string;
  category_id: string | null;
  price: string | number;
  quantity: number;
  low_stock_threshold: number;
  expiry_date: string | null;
  is_active: boolean;
  is_available: boolean;
  created_at: string;
  updated_at: string;
}

export interface Category {
  id: string;
  name: string;
  description: string;
  is_active: boolean;
  created_at: string;
}

export interface StockMovement {
  id: string;
  product_id: string | null;
  product_name: string;
  quantity_change: number;
  reason: string;
  actor: string;
  created_at: string;
}

export interface ProductPayload {
  sku: string;
  name: string;
  description: string;
  category_id: string | null;
  price: number;
  quantity?: number;
  low_stock_threshold: number;
  expiry_date: string | null;
}
