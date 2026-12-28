import products from "../../data/products";

function LowStockDashboard() {
  const lowStockProducts = products.filter(
    (product) => product.quantity <= product.reorder_level
  );

  return (
    <section className="page">
      <h1>Low-stock Dashboard</h1>

      <p>
        Products that need replenishment: {lowStockProducts.length}
      </p>

      {lowStockProducts.map((product) => (
        <p key={product.id}>
          {product.name} — Quantity: {product.quantity}
        </p>
      ))}
    </section>
  );
}

export default LowStockDashboard;
