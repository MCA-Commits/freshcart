import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import CategorySection from "../components/CategorySection";
import FilterPanel from "../components/FilterPanel";
import ProductCard from "../components/ProductCard";
import SearchBar from "../components/SearchBar";
import productService from "../services/productService";
import "../styles.css";

function Products() {
  const [searchParams] = useSearchParams();
  const [products, setProducts] = useState([]);
  const [search, setSearch] = useState("");
  const [filters, setFilters] = useState({
    category: searchParams.get("category") || "",
    minPrice: "",
    maxPrice: "",
    availability: "",
  });
  const [sort, setSort] = useState("latest");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [demoMode, setDemoMode] = useState(false);
  const [reload, setReload] = useState(0);
  const availableProducts = products.filter((product) => product.isAvailable).length;
  const availableUnits = products.reduce(
    (total, product) => total + (product.isAvailable ? product.stock : 0),
    0,
  );

  useEffect(() => {
    const controller = new AbortController();
    const timeout = window.setTimeout(async () => {
      setLoading(true);
      setError("");

      const params = { sort };
      if (search.trim()) params.q = search.trim();
      if (filters.category) params.category = filters.category;
      if (filters.minPrice !== "") params.minPrice = filters.minPrice;
      if (filters.maxPrice !== "") params.maxPrice = filters.maxPrice;
      if (filters.availability) params.availability = filters.availability;

      try {
        const result = await productService.getProducts(params, controller.signal);
        setProducts(result.products);
        setDemoMode(result.demoMode);
      } catch (requestError) {
        if (!controller.signal.aborted) setError(requestError.message);
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }, search.trim() ? 250 : 0);

    return () => {
      window.clearTimeout(timeout);
      controller.abort();
    };
  }, [filters, reload, search, sort]);

  return (
    <div className="catalogue-module">
      <section className="catalogue-hero">
        <div className="container hero-content">
          <div className="hero-copy">
            <span className="hero-kicker">Your neighbourhood market</span>
            <h1>Fresh groceries.<br /><span>Happier days.</span></h1>
            <p>Everyday favourites and farm-fresh finds, picked for you.</p>
            <a className="btn btn-light btn-lg rounded-pill hero-button" href="#catalogue">
              Explore the catalogue <span aria-hidden="true">↓</span>
            </a>
          </div>
          <div className="hero-art" aria-hidden="true">
            <span className="hero-fruit fruit-one">🍊</span>
            <span className="hero-fruit fruit-two">🥑</span>
            <span className="hero-fruit fruit-three">🍓</span>
            <span className="hero-sparkle sparkle-one">✳</span>
            <span className="hero-sparkle sparkle-two">✳</span>
          </div>
        </div>
      </section>

      <div className="container catalogue-container" id="catalogue">
        <CategorySection
          selectedCategory={filters.category}
          onSelect={(category) => setFilters((current) => ({ ...current, category }))}
        />

        <div className="catalogue-toolbar">
          <div>
            <p className="eyebrow mb-1">The good stuff</p>
            <h2 className="h3 mb-0">Our products</h2>
          </div>
          <div className="toolbar-search">
            <SearchBar value={search} onChange={setSearch} />
          </div>
        </div>

        {demoMode && (
          <div className="alert alert-warning" role="status">
            The live catalogue is unavailable. Showing bundled Indian grocery samples; connect MongoDB and start the backend for live catalogue and stock data.
          </div>
        )}

        <div className="row g-4 align-items-start">
          <div className="col-12 col-lg-3">
            <FilterPanel filters={filters} onChange={setFilters} />
          </div>
          <div className="col-12 col-lg-9">
            <div className="results-toolbar">
              <p className="results-count mb-0" aria-live="polite">
                {loading
                  ? "Finding fresh picks..."
                  : `${products.length} ${products.length === 1 ? "product" : "products"} · ${availableProducts} available · ${availableUnits} units in stock`}
              </p>
              <div className="sort-control">
                <label htmlFor="sort-products">Sort by</label>
                <select
                  id="sort-products"
                  className="form-select"
                  value={sort}
                  onChange={(event) => setSort(event.target.value)}
                >
                  <option value="latest">Latest products</option>
                  <option value="price-asc">Price: Low to High</option>
                  <option value="price-desc">Price: High to Low</option>
                  <option value="name-asc">Product Name A-Z</option>
                  <option value="name-desc">Product Name Z-A</option>
                </select>
              </div>
            </div>

            {error && (
              <div className="alert alert-danger d-flex flex-wrap justify-content-between align-items-center gap-2" role="alert">
                <span>{error}</span>
                <button className="btn btn-sm btn-outline-danger" onClick={() => setReload((value) => value + 1)}>
                  Retry
                </button>
              </div>
            )}

            {loading ? (
              <div className="loading-state" role="status">
                <div className="spinner-border text-success" aria-hidden="true" />
                <span>Loading fresh products...</span>
              </div>
            ) : error ? null : products.length > 0 ? (
              <div className="row row-cols-1 row-cols-sm-2 row-cols-xl-3 g-4">
                {products.map((product) => (
                  <div className="col" key={product._id}>
                    <ProductCard product={product} />
                  </div>
                ))}
              </div>
            ) : (
              <div className="empty-state">
                <span className="empty-state-icon" aria-hidden="true">🧺</span>
                <h3 className="h5">No products found</h3>
                <p>Try a different search or adjust your filters.</p>
                <button
                  className="btn btn-outline-success rounded-pill"
                  onClick={() => {
                    setSearch("");
                    setFilters({ category: "", minPrice: "", maxPrice: "", availability: "" });
                  }}
                >
                  Clear search and filters
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default Products;
