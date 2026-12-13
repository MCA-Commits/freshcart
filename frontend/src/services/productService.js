import axios from "axios";
import { getDemoProduct, getDemoProducts } from "../data/sampleProducts";

const api = axios.create({
  baseURL: import.meta.env.VITE_CATALOGUE_API_URL || "/api/catalogue",
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
});

let demoMode = false;

function getErrorMessage(error) {
  if (axios.isAxiosError(error)) {
    return error.response?.data?.message || error.message || "Unable to reach the product service.";
  }
  return error instanceof Error ? error.message : "An unexpected error occurred.";
}

function canUseDemoData(error) {
  return axios.isAxiosError(error) && (!error.response || error.response.status >= 500);
}

const productService = {
  async getProducts(params = {}, signal) {
    try {
      const { data } = await api.get("/products", { params, signal });
      demoMode = false;
      return { products: data, demoMode };
    } catch (error) {
      if (axios.isCancel(error)) throw error;
      if (canUseDemoData(error)) {
        demoMode = true;
        return { products: getDemoProducts(params), demoMode };
      }
      throw new Error(getErrorMessage(error));
    }
  },

  async getProduct(id, signal) {
    if (demoMode) {
      const product = getDemoProduct(id);
      if (product) return { product, demoMode: true };
    }

    try {
      const { data } = await api.get(`/products/${encodeURIComponent(id)}`, { signal });
      demoMode = false;
      return { product: data, demoMode };
    } catch (error) {
      if (axios.isCancel(error)) throw error;
      if (canUseDemoData(error)) {
        const product = getDemoProduct(id);
        if (product) {
          demoMode = true;
          return { product, demoMode };
        }
      }
      throw new Error(getErrorMessage(error));
    }
  },
};

export default productService;
