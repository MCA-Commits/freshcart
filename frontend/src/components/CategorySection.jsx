const categories = [
  { name: "Fruits", icon: "🍎", tone: "category-fruits" },
  { name: "Vegetables", icon: "🥑", tone: "category-vegetables" },
  { name: "Dairy", icon: "🥛", tone: "category-dairy" },
  { name: "Bakery", icon: "🥐", tone: "category-bakery" },
  { name: "Beverages", icon: "🍊", tone: "category-beverages" },
  { name: "Snacks", icon: "🥜", tone: "category-snacks" },
  { name: "Pantry", icon: "🍚", tone: "category-pantry" },
];

function CategorySection({ selectedCategory, onSelect }) {
  return (
    <section className="category-section" aria-labelledby="category-title">
      <div className="section-heading">
        <div>
          <p className="eyebrow mb-1">Shop by aisle</p>
          <h2 id="category-title" className="h4 mb-0">Browse categories</h2>
        </div>
        {selectedCategory && (
          <button type="button" className="btn btn-sm btn-link" onClick={() => onSelect("")}>
            View all
          </button>
        )}
      </div>
      <div className="category-grid">
        {categories.map((category) => (
          <button
            type="button"
            className={`category-tile ${category.tone} ${
              selectedCategory === category.name ? "is-selected" : ""
            }`}
            key={category.name}
            aria-pressed={selectedCategory === category.name}
            onClick={() => onSelect(selectedCategory === category.name ? "" : category.name)}
          >
            <span className="category-icon" aria-hidden="true">{category.icon}</span>
            <span>{category.name}</span>
          </button>
        ))}
      </div>
    </section>
  );
}

export default CategorySection;
