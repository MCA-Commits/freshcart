import { useCallback, useEffect, useMemo, useState } from "react";

import { inventoryApi } from "./api";
import "./inventory.css";

const emptyProduct = {
  sku: "",
  name: "",
  description: "",
  image_url: null,
  category_id: null,
  price: 0,
  quantity: 0,
  low_stock_threshold: 5,
  expiry_date: null,
};

function formatDate(value) {
  if (!value) return "No expiry";
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(
    new Date(`${value}T00:00:00`),
  );
}

function formatTime(value) {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function ProductThumbnail({ product }) {
  if (product.image_url) {
    return (
      <img
        className="product-thumbnail"
        src={product.image_url}
        alt=""
        loading="lazy"
      />
    );
  }
  return (
    <div className="product-initial">
      {product.name.slice(0, 1).toUpperCase()}
    </div>
  );
}

function ProductCardImage({ product }) {
  if (product.image_url) {
    return <img src={product.image_url} alt="" loading="lazy" />;
  }
  return <span>{product.name.slice(0, 1).toUpperCase()}</span>;
}

export default function InventoryDashboard() {
  const [view, setView] = useState("overview");
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [lowStock, setLowStock] = useState([]);
  const [expiring, setExpiring] = useState([]);
  const [history, setHistory] = useState([]);
  const [search, setSearch] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [error, setError] = useState("");
  const [productDialog, setProductDialog] = useState(false);
  const [stockDialog, setStockDialog] = useState(null);
  const [categoryDialog, setCategoryDialog] = useState(false);
  const [saving, setSaving] = useState(false);

  const reload = useCallback(async (background = false) => {
    if (!background) setLoading(true);
    setError("");
    try {
      const [productRows, categoryRows] = await Promise.all([
        inventoryApi.products(),
        inventoryApi.categories(),
      ]);
      const [alerts, expiryRows, movements] = await Promise.all([
        inventoryApi.lowStock(),
        inventoryApi.expiring(),
        inventoryApi.history(),
      ]);
      setProducts(productRows);
      setCategories(categoryRows);
      setLowStock(alerts);
      setExpiring(expiryRows);
      setHistory(movements);
      setLastUpdated(new Date());
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not load inventory data",
      );
    } finally {
      if (!background) setLoading(false);
    }
  }, []);

  useEffect(() => {
    void reload();
    const interval = window.setInterval(() => void reload(true), 10_000);
    return () => window.clearInterval(interval);
  }, [reload]);

  const categoryNames = useMemo(
    () => new Map(categories.map((category) => [category.id, category.name])),
    [categories],
  );
  const filteredProducts = useMemo(() => {
    const query = search.trim().toLowerCase();
    return products.filter((product) => {
      const matchesCategory =
        !categoryFilter || product.category_id === categoryFilter;
      const searchableText =
        `${product.name} ${product.sku} ${categoryNames.get(product.category_id ?? "") || ""}`.toLowerCase();
      return matchesCategory && (!query || searchableText.includes(query));
    });
  }, [products, search, categoryFilter, categoryNames]);
  const unavailable = !lastUpdated && Boolean(error);

  async function runAction(action) {
    setSaving(true);
    setError("");
    try {
      await action();
      setProductDialog(false);
      setStockDialog(null);
      setCategoryDialog(false);
      await reload();
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "The change could not be saved",
      );
    } finally {
      setSaving(false);
    }
  }

  async function saveProduct(event, draft, original) {
    event.preventDefault();
    const { quantity, ...editableFields } = draft;
    const payload = original ? editableFields : { ...editableFields, quantity };
    await runAction(() =>
      original
        ? inventoryApi.updateProduct(original.id, payload)
        : inventoryApi.createProduct(payload),
    );
  }

  function archiveProduct(product) {
    if (
      window.confirm(
        `Archive ${product.name}? It will no longer be available for sale.`,
      )
    ) {
      void runAction(() => inventoryApi.archiveProduct(product.id));
    }
  }

  return (
    <div className="inv">
      <div className="app-shell">
        <aside className="sidebar">
          <a
            className="brand"
            href="#overview"
            onClick={(e) => {
              e.preventDefault();
              setView("overview");
            }}
            aria-label="FreshCart home"
          >
            <span className="brand-mark">F</span>
            <span>
              freshcart<span className="brand-dot">.</span>
            </span>
          </a>
          <div className="sidebar-label">WORKSPACE</div>
          <nav className="side-nav" aria-label="Inventory sections">
            <NavButton
              active={view === "overview"}
              onClick={() => setView("overview")}
              icon="▦"
            >
              Overview
            </NavButton>
            <NavButton
              active={view === "products"}
              onClick={() => setView("products")}
              icon="□"
            >
              Products
            </NavButton>
            <NavButton
              active={view === "categories"}
              onClick={() => setView("categories")}
              icon="◇"
            >
              Categories
            </NavButton>
            <NavButton
              active={view === "history"}
              onClick={() => setView("history")}
              icon="↻"
            >
              Stock history
            </NavButton>
          </nav>
          <div className="sidebar-bottom">
            <div className="sidebar-help">
              <span className="help-mark">?</span>
              <div>
                <strong>Inventory help</strong>
                <span>Manage your store stock</span>
              </div>
            </div>
            <div className="admin-profile">
              <div className="avatar">AN</div>
              <div>
                <strong>Anuciya</strong>
                <span>Inventory admin</span>
              </div>
              <span className="profile-menu">···</span>
            </div>
          </div>
        </aside>

        <main className="main-area">
          <header className="topbar">
            <div className="breadcrumb">
              <span>FreshCart</span>
              <span className="crumb-slash">/</span>
              <strong>Inventory</strong>
            </div>
            <button
              className="topbar-status live-status"
              onClick={() => void reload(true)}
              title="Refresh inventory now"
            >
              <span />
              Live ·{" "}
              {lastUpdated
                ? `Updated ${lastUpdated.toLocaleTimeString("en-IN", {
                    hour: "2-digit",
                    minute: "2-digit",
                    second: "2-digit",
                  })}`
                : "Connecting"}
            </button>
          </header>

          <div className="content">
            {error && (
              <div className="alert-banner" role="alert">
                <span>{error}</span>
                <button onClick={() => setError("")} aria-label="Dismiss error">
                  ×
                </button>
              </div>
            )}
            {view === "overview" && (
              <Overview
                products={products}
                lowStock={lowStock}
                expiring={expiring}
                categories={categories}
                loading={loading}
                unavailable={unavailable}
                categoryNames={categoryNames}
                onRetry={() => void reload(true)}
                onManageProducts={() => setView("products")}
                onAdjustStock={setStockDialog}
                onViewHistory={() => setView("history")}
              />
            )}
            {view === "products" && (
              <ProductsView
                products={filteredProducts}
                categories={categories}
                categoryNames={categoryNames}
                search={search}
                categoryFilter={categoryFilter}
                loading={loading}
                unavailable={unavailable}
                onRetry={() => void reload()}
                onSearch={setSearch}
                onCategoryChange={setCategoryFilter}
                onAdd={() => setProductDialog(null)}
                onEdit={(product) => setProductDialog(product)}
                onArchive={archiveProduct}
                onAdjustStock={setStockDialog}
              />
            )}
            {view === "categories" && (
              <CategoriesView
                categories={categories}
                products={products}
                saving={saving}
                onAdd={() => setCategoryDialog(null)}
                onEdit={(category) => setCategoryDialog(category)}
                onDelete={(category) => {
                  if (
                    window.confirm(`Delete category "${category.name}"?`)
                  ) {
                    void runAction(() =>
                      inventoryApi.deleteCategory(category.id),
                    );
                  }
                }}
              />
            )}
            {view === "history" && (
              <HistoryView history={history} loading={loading} />
            )}
            <footer className="page-footer">
              <span>FreshCart Inventory</span>
              <span>Stock stays accurate when every movement is recorded.</span>
            </footer>
          </div>
        </main>

        {productDialog !== false && (
          <ProductModal
            key={productDialog?.id ?? "new-product"}
            product={productDialog}
            categories={categories}
            saving={saving}
            onClose={() => setProductDialog(false)}
            onSubmit={(event, draft) =>
              void saveProduct(event, draft, productDialog)
            }
          />
        )}
        {stockDialog && (
          <StockModal
            product={stockDialog}
            saving={saving}
            onClose={() => setStockDialog(null)}
            onSubmit={(quantityChange, reason) =>
              void runAction(() =>
                inventoryApi.adjustStock(stockDialog.id, quantityChange, reason),
              )
            }
          />
        )}
        {categoryDialog !== false && (
          <CategoryModal
            key={categoryDialog?.id ?? "new-category"}
            category={categoryDialog}
            saving={saving}
            onClose={() => setCategoryDialog(false)}
            onSubmit={(name, description) =>
              void runAction(() =>
                categoryDialog
                  ? inventoryApi.updateCategory(
                      categoryDialog.id,
                      name,
                      description,
                    )
                  : inventoryApi.createCategory(name, description),
              )
            }
          />
        )}
      </div>
    </div>
  );
}

function NavButton({ active, icon, onClick, children }) {
  return (
    <button
      className={`nav-item${active ? " active" : ""}`}
      onClick={onClick}
    >
      <span className="nav-icon">{icon}</span>
      <span>{children}</span>
    </button>
  );
}

function PageHeading({ eyebrow, title, description, action }) {
  return (
    <div className="page-heading">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
      {action}
    </div>
  );
}

function Overview({
  products,
  lowStock,
  expiring,
  categories,
  loading,
  unavailable,
  categoryNames,
  onRetry,
  onManageProducts,
  onAdjustStock,
  onViewHistory,
}) {
  const activeProducts = products.filter((product) => product.is_active);
  const inStockCount = activeProducts.filter(
    (product) => product.is_available,
  ).length;
  const stockUnits = activeProducts.reduce(
    (total, product) => total + product.quantity,
    0,
  );

  return (
    <>
      <PageHeading
        eyebrow="STORE OPERATIONS"
        title="Inventory overview"
        description="A clear view of your products, stock levels, and upcoming expiries."
        action={
          <button
            className="button button-primary"
            onClick={onManageProducts}
          >
            <span>+</span> Manage products
          </button>
        }
      />
      <section className="inventory-hero" aria-label="FreshCart product catalogue">
        <div className="inventory-hero-copy">
          <span className="inventory-hero-kicker">A FRESHER WAY TO WORK</span>
          <h2>Good food starts with a clear view.</h2>
          <p>
            Browse your grocery catalogue, keep shelves stocked, and spot what
            needs attention.
          </p>
          <button
            className="inventory-hero-button"
            onClick={onManageProducts}
          >
            Browse products <span aria-hidden="true">→</span>
          </button>
          <span className="inventory-hero-note">
            <span /> Inventory syncs every 10 seconds
          </span>
        </div>
        <div className="inventory-hero-image">
          <img
            src="https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=1100&q=85"
            alt="Fresh produce at a grocery market"
          />
          <span className="inventory-hero-image-label">
            Fresh picks, all in one place
          </span>
        </div>
      </section>
      <section className="stats-grid" aria-label="Inventory summary">
        <StatCard
          label="Active products"
          value={unavailable || loading ? "—" : activeProducts.length}
          note={unavailable ? "API unavailable" : `${categories.length} categories`}
          icon="□"
          tone="green"
        />
        <StatCard
          label="Units in stock"
          value={unavailable || loading ? "—" : stockUnits.toLocaleString()}
          note={unavailable ? "Waiting for inventory API" : `${inStockCount} products available`}
          icon="▤"
          tone="blue"
        />
        <StatCard
          label="Low stock"
          value={unavailable || loading ? "—" : lowStock.length}
          note="At or below threshold"
          icon="!"
          tone="amber"
        />
        <StatCard
          label="Expiring soon"
          value={unavailable || loading ? "—" : expiring.length}
          note="Within the next 30 days"
          icon="◷"
          tone="rose"
        />
      </section>

      <section className="quick-start panel" aria-labelledby="quick-start-title">
        <div className="quick-start-heading">
          <div>
            <span className="eyebrow">QUICK START</span>
            <h2 id="quick-start-title">Try the sample inventory</h2>
            <p>
              A few sample groceries are added the first time an empty database
              starts. Explore and edit them freely.
            </p>
          </div>
          <span className="sample-count">
            {unavailable || loading ? "—" : products.length} products
          </span>
        </div>
        <div className="quick-steps">
          <button className="quick-step" onClick={onManageProducts}>
            <span className="step-number">01</span>
            <span>
              <strong>Browse products</strong>
              <small>Search the catalogue or add a new item.</small>
            </span>
            <span className="step-arrow">→</span>
          </button>
          <button
            className="quick-step"
            onClick={() => {
              const target = lowStock[0] ?? activeProducts[0];
              if (target) onAdjustStock(target);
              else onManageProducts();
            }}
          >
            <span className="step-number">02</span>
            <span>
              <strong>Adjust stock</strong>
              <small>Add or reduce units and record a reason.</small>
            </span>
            <span className="step-arrow">→</span>
          </button>
          <button className="quick-step" onClick={onViewHistory}>
            <span className="step-number">03</span>
            <span>
              <strong>Review stock history</strong>
              <small>See each adjustment and its timestamp.</small>
            </span>
            <span className="step-arrow">→</span>
          </button>
        </div>
      </section>

      <section className="overview-grid">
        <div className="panel alert-panel">
          <div className="panel-heading">
            <div>
              <h2>Stock alerts</h2>
              <p>Products that need attention</p>
            </div>
            <span className="count-pill amber-pill">{lowStock.length}</span>
          </div>
          {loading ? (
            <Loading />
          ) : unavailable ? (
            <UnavailableState onRetry={onRetry} />
          ) : lowStock.length === 0 ? (
            <EmptyState
              title="All stocked up"
              text="No low-stock products to review."
            />
          ) : (
            <div className="alert-list">
              {lowStock.slice(0, 5).map((product) => (
                <div className="alert-row" key={product.id}>
                  <ProductThumbnail product={product} />
                  <div className="alert-product">
                    <strong>{product.name}</strong>
                    <span>
                      {categoryNames.get(product.category_id ?? "") ||
                        "Uncategorized"}
                    </span>
                  </div>
                  <div className="alert-quantity">
                    <strong>{product.quantity}</strong>
                    <span>left</span>
                  </div>
                  <button
                    className="text-button"
                    onClick={() => onAdjustStock(product)}
                  >
                    Restock
                  </button>
                </div>
              ))}
            </div>
          )}
          {lowStock.length > 5 && (
            <button className="panel-link" onClick={onManageProducts}>
              View all alerts <span>→</span>
            </button>
          )}
        </div>

        <div className="panel expiry-panel">
          <div className="panel-heading">
            <div>
              <h2>Expiry watch</h2>
              <p>Expiring in the next 30 days</p>
            </div>
            <span className="count-pill rose-pill">{expiring.length}</span>
          </div>
          {loading ? (
            <Loading />
          ) : unavailable ? (
            <UnavailableState onRetry={onRetry} />
          ) : expiring.length === 0 ? (
            <EmptyState
              title="Nothing expiring soon"
              text="We'll show products that need a date check here."
            />
          ) : (
            <div className="expiry-list">
              {expiring.slice(0, 5).map((product) => (
                <div className="expiry-row" key={product.id}>
                  <div>
                    <strong>{product.name}</strong>
                    <span>{product.quantity} units</span>
                  </div>
                  <span
                    className={`expiry-date${
                      product.expiry_date &&
                      product.expiry_date <
                        new Date().toISOString().slice(0, 10)
                        ? " expired"
                        : ""
                    }`}
                  >
                    {formatDate(product.expiry_date)}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      <section className="panel recent-products">
        <div className="panel-heading">
          <div>
            <h2>Product snapshot</h2>
            <p>Your latest active catalogue items</p>
          </div>
          <button className="panel-link" onClick={onManageProducts}>
            See all products <span>→</span>
          </button>
        </div>
        {loading ? (
          <Loading />
        ) : unavailable ? (
          <UnavailableState onRetry={onRetry} />
        ) : activeProducts.length === 0 ? (
          <EmptyState
            title="Your catalogue is ready"
            text="Add a product to see its photo and stock details here."
          />
        ) : (
          <div className="overview-product-grid">
            {activeProducts.slice(0, 4).map((product) => (
              <button
                className="overview-product"
                key={product.id}
                onClick={onManageProducts}
                aria-label={`Browse ${product.name} in the catalogue`}
              >
                <span className="overview-product-image">
                  <ProductCardImage product={product} />
                </span>
                <span className="overview-product-copy">
                  <span>
                    {categoryNames.get(product.category_id ?? "") || "Grocery"}
                  </span>
                  <strong>{product.name}</strong>
                  <small>
                    ₹{Number(product.price).toFixed(2)}{" "}
                    <i aria-hidden="true">·</i> {product.quantity} in stock
                  </small>
                </span>
                <span className="overview-product-arrow" aria-hidden="true">
                  ↗
                </span>
              </button>
            ))}
          </div>
        )}
      </section>
    </>
  );
}

function StatCard({ label, value, note, icon, tone }) {
  return (
    <article className="stat-card">
      <div className={`stat-icon ${tone}`}>{icon}</div>
      <div className="stat-copy">
        <span>{label}</span>
        <strong>{value}</strong>
        <small>{note}</small>
      </div>
      <span className="stat-arrow">↗</span>
    </article>
  );
}

function ProductsView({
  products,
  categories,
  categoryNames,
  search,
  categoryFilter,
  loading,
  unavailable,
  onRetry,
  onSearch,
  onCategoryChange,
  onAdd,
  onEdit,
  onArchive,
  onAdjustStock,
}) {
  return (
    <>
      <PageHeading
        eyebrow="CATALOGUE"
        title="Products"
        description="Create products, update details, and keep availability up to date."
        action={
          <button className="button button-primary" onClick={onAdd}>
            <span>+</span> Add product
          </button>
        }
      />
      <section className="panel products-panel">
        <div className="toolbar">
          <div className="toolbar-title">
            <h2>All products</h2>
            <span className="count-pill neutral-pill">{products.length}</span>
          </div>
          <div className="toolbar-actions">
            <label className="search-box">
              <span>⌕</span>
              <input
                aria-label="Search products"
                value={search}
                onChange={(event) => onSearch(event.target.value)}
                placeholder="Search name, SKU or category"
              />
            </label>
            <label className="filter-select">
              <span className="sr-only">Filter by category</span>
              <select
                value={categoryFilter}
                onChange={(event) => onCategoryChange(event.target.value)}
              >
                <option value="">All categories</option>
                {categories.map((category) => (
                  <option value={category.id} key={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
            </label>
            <button
              className="button button-outline"
              onClick={() => {
                onSearch("");
                onCategoryChange("");
              }}
            >
              Clear
            </button>
          </div>
        </div>
        {loading ? (
          <Loading />
        ) : unavailable ? (
          <UnavailableState onRetry={onRetry} />
        ) : products.length === 0 ? (
          <EmptyState
            title="No products found"
            text="Add a product or change your search."
          />
        ) : (
          <ProductGrid
            products={products}
            categories={categoryNames}
            onEdit={onEdit}
            onArchive={onArchive}
            onAdjustStock={onAdjustStock}
          />
        )}
        <span className="sr-only">
          {categories.length} product categories available
        </span>
      </section>
    </>
  );
}

function ProductGrid({ products, categories, onEdit, onArchive, onAdjustStock }) {
  return (
    <div className="product-grid">
      {products.map((product) => {
        const status = !product.is_active
          ? "Archived"
          : !product.is_available
            ? "Unavailable"
            : product.quantity <= product.low_stock_threshold
              ? "Low stock"
              : "In stock";
        return (
          <article className="product-card" key={product.id}>
            <div className="product-card-image">
              <ProductCardImage product={product} />
              <span
                className={`status-badge ${status.toLowerCase().replace(" ", "-")}`}
              >
                <span />
                {status}
              </span>
            </div>
            <div className="product-card-body">
              <div className="product-card-heading">
                <div>
                  <h3>{product.name}</h3>
                  <span>SKU {product.sku}</span>
                </div>
                <strong>₹{Number(product.price).toFixed(2)}</strong>
              </div>
              <p>{product.description || "No product description added."}</p>
              <div className="product-card-meta">
                <span>{categories.get(product.category_id ?? "") || "Uncategorized"}</span>
                <span>{product.quantity} units</span>
                <span>{formatDate(product.expiry_date)}</span>
              </div>
              <div className="product-card-actions">
                {product.is_active && (
                  <button
                    className="button button-outline"
                    onClick={() => onAdjustStock(product)}
                  >
                    Adjust stock
                  </button>
                )}
                <button
                  className="icon-button"
                  title="Edit product"
                  aria-label={`Edit ${product.name}`}
                  onClick={() => onEdit(product)}
                >
                  ✎
                </button>
                {product.is_active && (
                  <button
                    className="icon-button danger-icon"
                    title="Archive product"
                    aria-label={`Archive ${product.name}`}
                    onClick={() => onArchive(product)}
                  >
                    ×
                  </button>
                )}
              </div>
            </div>
          </article>
        );
      })}
    </div>
  );
}

function CategoriesView({
  categories,
  products,
  saving,
  onAdd,
  onEdit,
  onDelete,
}) {
  return (
    <>
      <PageHeading
        eyebrow="ORGANIZATION"
        title="Categories"
        description="Group products so your catalogue stays easy to browse."
        action={
          <button className="button button-primary" onClick={onAdd}>
            <span>+</span> Add category
          </button>
        }
      />
      <section className="category-grid">
        {categories.length === 0 ? (
          <div className="panel category-empty">
            <EmptyState
              title="No categories yet"
              text="Create a category to organize your products."
            />
          </div>
        ) : (
          categories.map((category) => {
            const count = products.filter(
              (product) => product.category_id === category.id,
            ).length;
            return (
              <article className="panel category-card" key={category.id}>
                <div className="category-symbol">
                  {category.name.slice(0, 1).toUpperCase()}
                </div>
                <div className="category-copy">
                  <h2>{category.name}</h2>
                  <p>{category.description || "No description"}</p>
                  <span>
                    {count} {count === 1 ? "product" : "products"}
                  </span>
                </div>
                <div className="category-actions">
                  <button
                    className="icon-button"
                    aria-label={`Edit ${category.name}`}
                    onClick={() => onEdit(category)}
                  >
                    ✎
                  </button>
                  <button
                    className="icon-button danger-icon"
                    aria-label={`Delete ${category.name}`}
                    disabled={saving}
                    onClick={() => onDelete(category)}
                  >
                    ×
                  </button>
                </div>
              </article>
            );
          })
        )}
      </section>
    </>
  );
}

function HistoryView({ history, loading }) {
  return (
    <>
      <PageHeading
        eyebrow="AUDIT TRAIL"
        title="Stock history"
        description="Every stock adjustment is recorded with its reason and timestamp."
      />
      <section className="panel history-panel">
        <div className="toolbar">
          <div className="toolbar-title">
            <h2>Recent movements</h2>
            <span className="count-pill neutral-pill">{history.length}</span>
          </div>
        </div>
        {loading ? (
          <Loading />
        ) : history.length === 0 ? (
          <EmptyState
            title="No stock movements"
            text="Initial stock and later adjustments will show here."
          />
        ) : (
          <div className="table-wrap">
            <table className="data-table history-table">
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Change</th>
                  <th>Reason</th>
                  <th>Updated by</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {history.map((movement) => (
                  <tr key={movement.id}>
                    <td data-label="Product">
                      <strong>{movement.product_name}</strong>
                    </td>
                    <td data-label="Change">
                      <span
                        className={`movement-change ${
                          movement.quantity_change > 0 ? "positive" : "negative"
                        }`}
                      >
                        {movement.quantity_change > 0 ? "+" : ""}
                        {movement.quantity_change}
                      </span>
                    </td>
                    <td data-label="Reason">{movement.reason}</td>
                    <td data-label="Updated by">{movement.actor}</td>
                    <td data-label="Date">{formatTime(movement.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}

function ProductModal({ product, categories, saving, onClose, onSubmit }) {
  const [draft, setDraft] = useState(() =>
    product
      ? {
          sku: product.sku,
          name: product.name,
          description: product.description,
          image_url: product.image_url,
          category_id: product.category_id,
          price: Number(product.price),
          quantity: product.quantity,
          low_stock_threshold: product.low_stock_threshold,
          expiry_date: product.expiry_date,
        }
      : { ...emptyProduct },
  );

  function change(key, value) {
    setDraft((current) => ({ ...current, [key]: value }));
  }

  function browseImage(file) {
    if (!file) return;
    if (!["image/png", "image/jpeg", "image/webp"].includes(file.type)) {
      window.alert("Choose a PNG, JPEG, or WebP image.");
      return;
    }
    if (file.size > 2_000_000) {
      window.alert("Choose an image smaller than 2 MB.");
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === "string") {
        change("image_url", reader.result);
      }
    };
    reader.onerror = () => window.alert("The selected image could not be read.");
    reader.readAsDataURL(file);
  }

  return (
    <Modal
      onClose={onClose}
      title={product ? "Edit product" : "Add a product"}
      subtitle="Product details and stock information"
    >
      <form
        className="form-grid"
        onSubmit={(event) => onSubmit(event, draft)}
      >
        <label className="field">
          <span>Product name</span>
          <input
            required
            maxLength={120}
            value={draft.name}
            onChange={(event) => change("name", event.target.value)}
            placeholder="e.g. Organic avocados"
          />
        </label>
        <label className="field">
          <span>SKU</span>
          <input
            required
            maxLength={64}
            value={draft.sku}
            onChange={(event) => change("sku", event.target.value)}
            placeholder="e.g. FR-AVO-01"
          />
        </label>
        <div className="image-field field-full">
          <div className="image-preview">
            {draft.image_url ? (
              <img src={draft.image_url} alt="Product preview" />
            ) : (
              <span>Product image</span>
            )}
          </div>
          <div className="image-field-controls">
            <label className="field">
              <span>Upload product image</span>
              <input
                type="file"
                accept="image/png,image/jpeg,image/webp"
                onChange={(event) => browseImage(event.target.files?.[0])}
              />
            </label>
            <label className="field">
              <span>Or paste an image link</span>
              <input
                type="url"
                maxLength={2048}
                value={draft.image_url?.startsWith("data:") ? "" : draft.image_url || ""}
                onChange={(event) =>
                  change("image_url", event.target.value || null)
                }
                placeholder="https://example.com/product.jpg"
              />
            </label>
            {draft.image_url && (
              <button
                type="button"
                className="button button-outline"
                onClick={() => change("image_url", null)}
              >
                Remove image
              </button>
            )}
          </div>
        </div>
        <label className="field">
          <span>Category</span>
          <select
            value={draft.category_id ?? ""}
            onChange={(event) =>
              change("category_id", event.target.value || null)
            }
          >
            <option value="">Uncategorized</option>
            {categories.map((category) => (
              <option value={category.id} key={category.id}>
                {category.name}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          <span>Price</span>
          <div className="input-prefix">
            <span>₹</span>
            <input
              required
              type="number"
              min="0"
              step="0.01"
              value={draft.price}
              onChange={(event) => change("price", Number(event.target.value))}
            />
          </div>
        </label>
        {!product && (
          <label className="field">
            <span>Starting quantity</span>
            <input
              required
              type="number"
              min="0"
              step="1"
              value={draft.quantity}
              onChange={(event) =>
                change("quantity", Number(event.target.value))
              }
            />
          </label>
        )}
        <label className="field">
          <span>Low-stock alert at</span>
          <input
            required
            type="number"
            min="0"
            step="1"
            value={draft.low_stock_threshold}
            onChange={(event) =>
              change("low_stock_threshold", Number(event.target.value))
            }
          />
        </label>
        <label className="field">
          <span>
            Expiry date <small>(optional)</small>
          </span>
          <input
            type="date"
            value={draft.expiry_date || ""}
            onChange={(event) =>
              change("expiry_date", event.target.value || null)
            }
          />
        </label>
        <label className="field field-full">
          <span>
            Description <small>(optional)</small>
          </span>
          <textarea
            rows={3}
            maxLength={2000}
            value={draft.description}
            onChange={(event) => change("description", event.target.value)}
            placeholder="Add product details"
          />
        </label>
        <div className="modal-actions field-full">
          <button
            type="button"
            className="button button-outline"
            onClick={onClose}
          >
            Cancel
          </button>
          <button
            type="submit"
            className="button button-primary"
            disabled={saving}
          >
            {saving
              ? "Saving..."
              : product
                ? "Save changes"
                : "Create product"}
          </button>
        </div>
      </form>
    </Modal>
  );
}

function StockModal({ product, saving, onClose, onSubmit }) {
  const [quantityChange, setQuantityChange] = useState(1);
  const [reason, setReason] = useState("");
  const resultingQuantity = product.quantity + quantityChange;
  return (
    <Modal
      onClose={onClose}
      title="Adjust stock"
      subtitle={`Update quantity for ${product.name}`}
    >
      <form
        className="form-grid"
        onSubmit={(event) => {
          event.preventDefault();
          onSubmit(quantityChange, reason);
        }}
      >
        <div className="stock-current field-full">
          <span>Current quantity</span>
          <strong>
            {product.quantity}
            <small> units</small>
          </strong>
        </div>
        <label className="field field-full">
          <span>
            Change quantity{" "}
            <small>(use a negative number to reduce stock)</small>
          </span>
          <input
            required
            type="number"
            step="1"
            value={quantityChange}
            onChange={(event) => setQuantityChange(Number(event.target.value))}
          />
        </label>
        <label className="field field-full">
          <span>Reason for adjustment</span>
          <input
            required
            maxLength={240}
            value={reason}
            onChange={(event) => setReason(event.target.value)}
            placeholder="e.g. New delivery received"
          />
        </label>
        <div
          className={`quantity-preview field-full${
            resultingQuantity < 0 ? " invalid" : ""
          }`}
        >
          <span>New quantity</span>
          <strong>{resultingQuantity} units</strong>
        </div>
        <div className="modal-actions field-full">
          <button
            type="button"
            className="button button-outline"
            onClick={onClose}
          >
            Cancel
          </button>
          <button
            type="submit"
            className="button button-primary"
            disabled={
              saving ||
              !reason.trim() ||
              quantityChange === 0 ||
              resultingQuantity < 0
            }
          >
            {saving ? "Saving..." : "Save adjustment"}
          </button>
        </div>
      </form>
    </Modal>
  );
}

function CategoryModal({ category, saving, onClose, onSubmit }) {
  const [name, setName] = useState(category?.name || "");
  const [description, setDescription] = useState(category?.description || "");
  return (
    <Modal
      onClose={onClose}
      title={category ? "Edit category" : "Add a category"}
      subtitle="Keep products organized for your store"
    >
      <form
        className="form-grid"
        onSubmit={(event) => {
          event.preventDefault();
          onSubmit(name.trim(), description.trim());
        }}
      >
        <label className="field field-full">
          <span>Category name</span>
          <input
            required
            maxLength={80}
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="e.g. Fresh produce"
          />
        </label>
        <label className="field field-full">
          <span>
            Description <small>(optional)</small>
          </span>
          <textarea
            rows={3}
            maxLength={1000}
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Describe this category"
          />
        </label>
        <div className="modal-actions field-full">
          <button
            type="button"
            className="button button-outline"
            onClick={onClose}
          >
            Cancel
          </button>
          <button
            type="submit"
            className="button button-primary"
            disabled={saving}
          >
            {saving
              ? "Saving..."
              : category
                ? "Save category"
                : "Create category"}
          </button>
        </div>
      </form>
    </Modal>
  );
}

function Modal({ title, subtitle, onClose, children }) {
  useEffect(() => {
    function onKeyDown(event) {
      if (event.key === "Escape") onClose();
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [onClose]);
  return (
    <div
      className="modal-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <section
        className="modal-card"
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-title"
      >
        <div className="modal-heading">
          <div>
            <h2 id="modal-title">{title}</h2>
            <p>{subtitle}</p>
          </div>
          <button
            className="icon-button close-modal"
            onClick={onClose}
            aria-label="Close dialog"
          >
            ×
          </button>
        </div>
        {children}
      </section>
    </div>
  );
}

function Loading() {
  return (
    <div className="loading-state">
      <span className="spinner" />
      Loading inventory...
    </div>
  );
}

function UnavailableState({ onRetry }) {
  return (
    <div className="empty-state" role="status">
      <div className="empty-icon">!</div>
      <strong>Inventory API unavailable</strong>
      <span>Check the backend connection and try again.</span>
      <button className="button button-outline" onClick={onRetry}>
        Retry
      </button>
    </div>
  );
}

function EmptyState({ title, text }) {
  return (
    <div className="empty-state">
      <div className="empty-icon">□</div>
      <strong>{title}</strong>
      <span>{text}</span>
    </div>
  );
}
