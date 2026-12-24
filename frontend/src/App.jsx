import Layout from "./layouts/Layout";
import ProductCard from "./components/ProductCard";
import products from "./data/products";

function App() {
  return (
    <Layout>
      <section className="hero" id="home">
        <h1>Welcome to StockPilot</h1>
        <p>Smart Inventory Management System</p>
      </section>

      <section className="products-section" id="products">
        <h2>Our Products</h2>

        <div className="products-grid">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      </section>
    </Layout>
  );
}

export default App;