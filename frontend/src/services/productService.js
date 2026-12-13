import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_CATALOGUE_API_URL || "/api/catalogue",
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
});

function getErrorMessage(error) {
  if (axios.isAxiosError(error)) {
    return error.response?.data?.message || error.message || "Unable to reach the product service.";
  }
  return error instanceof Error ? error.message : "An unexpected error occurred.";
}

const productService = {
  async getProducts(params = {}, signal) {
    try {
      const { data } = await api.get("/products", { params, signal });
      return { products: data, demoMode: false };
    } catch (error) {
      if (axios.isCancel(error)) throw error;
      throw new Error(getErrorMessage(error));
    }
  },

  async getProduct(id, signal) {
    try {
      const { data } = await api.get(`/products/${encodeURIComponent(id)}`, { signal });
      return { product: data, demoMode: false };
    } catch (error) {
      if (axios.isCancel(error)) throw error;
      throw new Error(getErrorMessage(error));
    }
  },
};

export default productService;
