function SearchBar({ value, onChange }) {
  return (
    <div className="search-field">
      <label className="visually-hidden" htmlFor="product-search">
        Search products or categories
      </label>
      <span className="search-icon" aria-hidden="true">⌕</span>
      <input
        id="product-search"
        className="form-control form-control-lg"
        type="search"
        placeholder="Search apples, dairy, snacks..."
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
      {value && (
        <button
          type="button"
          className="search-clear"
          onClick={() => onChange("")}
          aria-label="Clear search"
        >
          ×
        </button>
      )}
    </div>
  );
}

export default SearchBar;
