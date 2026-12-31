
import { useEffect, useState } from "react";

import { useAuth } from "../../context/useAuth";

import { getLowStockProducts } from "../../services/api";

import LoadingState from "../../components/LoadingState";
import ErrorMessage from "../../components/ErrorMessage";
import EmptyState from "../../components/EmptyState";

function LowStockDashboard() {
  const { token } = useAuth();

  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    let isActive = true;

    async function fetchLowStockProducts() {
      try {
        setLoading(true);
        setError("");

        const data = await getLowStockProducts(
          { page: 1, size: 50 },
          token
        );

        if (isActive) {
          setProducts(data.items || []);
        }
      } catch (err) {
        if (isActive) {
          setError(
            err.message || "Failed to load low-stock products."
          );
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    }

    if (token) {
      fetchLowStockProducts();
    }

    return () => {
      isActive = false;
    };
  }, [token, refreshKey]);

  function handleRefresh() {
    setRefreshKey((current) => current + 1);
  }

  return (
    <section className="page">
      <h1>Low-stock Dashboard</h1>

      <button
        type="button"
        onClick={handleRefresh}
        disabled={loading}
      >
        {loading ? "Refreshing..." : "Refresh"}
      </button>

      {!loading && !error && (
        <p>
          Products that need replenishment: {products.length}
        </p>
      )}

      {loading && (
        <LoadingState message="Loading low-stock products..." />
      )}

      {!loading && error && (
        <ErrorMessage message={error} />
      )}

      {!loading && !error && products.length === 0 && (
        <EmptyState
          title="No low-stock products"
          message="All products currently have sufficient stock."
        />
      )}

      {!loading && !error && products.length > 0 && (
        <div className="products-grid">
          {products.map((product) => (
            <div className="product-card" key={product.id}>
              <h3>{product.name}</h3>

              <p>
                <strong>SKU:</strong> {product.sku}
              </p>

              <p>
                <strong>Current Quantity:</strong>{" "}
                {product.quantity}
              </p>

              <p>
                <strong>Reorder Level:</strong>{" "}
                {product.reorder_level}
              </p>

              <p className="error">
                Stock needs replenishment.
              </p>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

export default LowStockDashboard;

