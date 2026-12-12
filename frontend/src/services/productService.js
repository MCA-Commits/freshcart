import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:5000/api",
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
      return data;
    } catch (error) {
      if (axios.isCancel(error)) throw error;
      throw new Error(getErrorMessage(error));
    }
  },

  async getProduct(id, signal) {
    try {
      const { data } = await api.get(`/products/${encodeURIComponent(id)}`, { signal });
      return data;
    } catch (error) {
      if (axios.isCancel(error)) throw error;
      throw new Error(getErrorMessage(error));
    }
  },
};

export default productService;
