import products from "../../data/products";
import ProductCard from "../../components/ProductCard";

function ProductsList() {
  return (
    <section className="page">
      <h1>Products</h1>
      <div className="products-grid">
        {products.map(product => <ProductCard key={product.id} product={product} />)}
      </div>
    </section>
  );
}
export default ProductsList;
