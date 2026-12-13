const categories = ["Fruits", "Vegetables", "Dairy", "Bakery", "Beverages", "Snacks", "Pantry"];

function FilterPanel({ filters, onChange }) {
  function update(key, value) {
    onChange({ ...filters, [key]: value });
  }

  return (
    <aside className="filter-panel" aria-label="Product filters">
      <div className="filter-heading">
        <h2 className="h5 mb-0">Filters</h2>
        <button
          type="button"
          className="btn btn-sm btn-link p-0"
          onClick={() => onChange({ category: "", minPrice: "", maxPrice: "", availability: "" })}
        >
          Clear all
        </button>
      </div>

      <div className="filter-group">
        <label className="form-label fw-semibold" htmlFor="filter-category">Category</label>
        <select
          id="filter-category"
          className="form-select"
          value={filters.category}
          onChange={(event) => update("category", event.target.value)}
        >
          <option value="">All categories</option>
          {categories.map((category) => <option key={category}>{category}</option>)}
        </select>
      </div>

      <fieldset className="filter-group">
        <legend className="form-label fw-semibold">Price range</legend>
        <div className="price-inputs">
          <label className="visually-hidden" htmlFor="min-price">Minimum price</label>
          <input
            id="min-price"
            className="form-control"
            type="number"
            min="0"
            step="0.01"
            placeholder="Min ₹"
            value={filters.minPrice}
            onChange={(event) => update("minPrice", event.target.value)}
          />
          <span aria-hidden="true">–</span>
          <label className="visually-hidden" htmlFor="max-price">Maximum price</label>
          <input
            id="max-price"
            className="form-control"
            type="number"
            min="0"
            step="0.01"
            placeholder="Max ₹"
            value={filters.maxPrice}
            onChange={(event) => update("maxPrice", event.target.value)}
          />
        </div>
      </fieldset>

      <div className="filter-group">
        <label className="form-label fw-semibold" htmlFor="availability">Availability</label>
        <select
          id="availability"
          className="form-select"
          value={filters.availability}
          onChange={(event) => update("availability", event.target.value)}
        >
          <option value="">All products</option>
          <option value="available">In stock</option>
          <option value="unavailable">Out of stock</option>
        </select>
      </div>
    </aside>
  );
}

export default FilterPanel;
