
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/useAuth";

function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login", { replace: true });
  }

  const isAdmin = user?.role === "admin";

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <h2>StockPilot</h2>
      </div>

      <div className="navbar-links">
        <NavLink to="/products">Products</NavLink>

        {isAdmin && (
          <>
            <NavLink to="/products/add">Add Product</NavLink>
            <NavLink to="/suppliers">Suppliers</NavLink>
          </>
        )}

        {!isAdmin && (
          <NavLink to="/suppliers">Suppliers</NavLink>
        )}

        <NavLink to="/stock">Stock In/Out</NavLink>
        <NavLink to="/orders">Orders</NavLink>
        <NavLink to="/orders/create">Create Order</NavLink>
        <NavLink to="/dashboard/low-stock">Low Stock</NavLink>

        {user && (
          <span className="navbar-user">
            {user.name} ({user.role})
          </span>
        )}

        <button type="button" onClick={handleLogout}>
          Logout
        </button>
      </div>
    </nav>
  );
}

export default Navbar;

