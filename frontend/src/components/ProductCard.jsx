function ProductCard({ product }) {
  return (
    <div className="product-card">
      <h3>{product.name}</h3>

      <p>
        <strong>SKU:</strong> {product.sku}
      </p>

      <p>
        <strong>Price:</strong> INR {product.unit_price.toLocaleString("en-IN")}
      </p>

      <p>
        <strong>Quantity:</strong> {product.quantity}
      </p>
    </div>
  );
}

export default ProductCard;