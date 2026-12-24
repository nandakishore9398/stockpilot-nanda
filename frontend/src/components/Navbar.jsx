function Navbar() {
  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <h2>StockPilot</h2>
      </div>

      <div className="navbar-links">
        <a href="#home">Home</a>
        <a href="#products">Products</a>
        <a href="#footer">About</a>
      </div>
    </nav>
  );
}

export default Navbar;