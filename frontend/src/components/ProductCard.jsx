
import { Link } from "react-router-dom";

function ProductCard({ product, isAdmin = false }) {
  return (
    <div className="product-card">
      <h3>{product.name}</h3>

      <p>
        <strong>SKU:</strong> {product.sku}
      </p>

      <p>
        <strong>Price:</strong> INR{" "}
        {product.unit_price.toLocaleString("en-IN")}
      </p>

      <p>
        <strong>Quantity:</strong> {product.quantity}
      </p>

      {isAdmin && (
        <Link
          to={`/products/edit/${product.id}`}
          className="edit-product-button"
        >
          Edit Product
        </Link>
      )}
    </div>
  );
}

export default ProductCard;
