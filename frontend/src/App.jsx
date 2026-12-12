import { Link, Navigate, Route, Routes } from "react-router-dom";
import Products from "./pages/Products";
import ProductDetails from "./pages/ProductDetails";

function App() {
  return (
    <div className="app-shell">
      <header className="site-header">
        <nav className="navbar navbar-expand bg-white">
          <div className="container">
            <Link className="navbar-brand fw-bold text-success fs-3" to="/">
              <span aria-hidden="true">🥬</span> FreshCart
            </Link>
            <span className="header-note d-none d-sm-inline">
              Fresh picks, delivered with care
            </span>
            <Link className="btn btn-success rounded-pill px-3" to="/">
              Shop groceries
            </Link>
          </div>
        </nav>
      </header>

      <main>
        <Routes>
          <Route path="/" element={<Products />} />
          <Route path="/products/:id" element={<ProductDetails />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>

      <footer className="site-footer">
        <div className="container d-flex flex-column flex-sm-row justify-content-between gap-2">
          <span>© {new Date().getFullYear()} FreshCart</span>
          <span>Good food, thoughtfully delivered.</span>
        </div>
      </footer>
    </div>
  );
}

export default App;
