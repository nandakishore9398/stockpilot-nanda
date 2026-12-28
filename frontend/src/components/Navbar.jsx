import { NavLink } from "react-router-dom";

function Navbar() {
  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <h2>StockPilot</h2>
      </div>

      <div className="navbar-links">
        <NavLink to="/products">Products</NavLink>
        <NavLink to="/products/add">Add Product</NavLink>
        <NavLink to="/suppliers">Suppliers</NavLink>
        <NavLink to="/stock">Stock In/Out</NavLink>
        <NavLink to="/orders/create">Create Order</NavLink>
        <NavLink to="/dashboard/low-stock">Low Stock</NavLink>
        <NavLink to="/login">Login</NavLink>
      </div>
    </nav>
  );
}

export default Navbar;