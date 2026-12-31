
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import LoadingState from "../../components/LoadingState";
import ErrorMessage from "../../components/ErrorMessage";
import EmptyState from "../../components/EmptyState";

import ProductCard from "../../components/ProductCard";
import {
  getProducts,
  getSuppliers,
  deleteProduct,
} from "../../services/api";
import { useAuth } from "../../context/useAuth";

function ProductsList() {
  const navigate = useNavigate();
  const { token, user } = useAuth();

  const isAdmin = user?.role === "admin";

  const [products, setProducts] = useState([]);
  const [suppliers, setSuppliers] = useState([]);

  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);

  const [search, setSearch] = useState("");
  const [supplierId, setSupplierId] = useState("");
  const [lowStock, setLowStock] = useState(false);
  const [sortBy, setSortBy] = useState("");
  const [order, setOrder] = useState("asc");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [deletingId, setDeletingId] = useState(null);
  const [deleteError, setDeleteError] = useState("");

  const [refreshKey, setRefreshKey] = useState(0);

  const pageSize = 10;
  const totalPages = Math.ceil(total / pageSize);

  // Fetch suppliers
  useEffect(() => {
    async function fetchSuppliers() {
      try {
        const data = await getSuppliers(token);
        setSuppliers(data);
      } catch (err) {
        console.error("Failed to load suppliers:", err);
      }
    }

    if (token) {
      fetchSuppliers();
    }
  }, [token]);

  // Fetch products
  useEffect(() => {
    let isActive = true;

    async function fetchProducts() {
      try {
        setLoading(true);
        setError("");

        const data = await getProducts(
          {
            page,
            size: pageSize,
            search,
            supplier_id: supplierId || undefined,
            low_stock: lowStock ? true : undefined,
            sort_by: sortBy || undefined,
            order,
          },
          token
        );

        if (isActive) {
          setProducts(data.items);
          setTotal(data.total);
        }
      } catch (err) {
        if (isActive) {
          setError(err.message || "Failed to load products.");
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    }

    if (token) {
      fetchProducts();
    }

    return () => {
      isActive = false;
    };
  }, [
    page,
    search,
    supplierId,
    lowStock,
    sortBy,
    order,
    token,
    refreshKey,
  ]);

  // Clear filters
  function resetFilters() {
    setSearch("");
    setSupplierId("");
    setLowStock(false);
    setSortBy("");
    setOrder("asc");
    setPage(1);
  }

  // Delete product
  async function handleDelete(product) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${product.name}"?`
    );

    if (!confirmed) {
      return;
    }

    try {
      setDeletingId(product.id);
      setDeleteError("");

      await deleteProduct(product.id, token);

      // If the deleted product was the last item on this page,
      // move to the previous page.
      if (products.length === 1 && page > 1) {
        setPage((current) => current - 1);
      } else {
        setRefreshKey((current) => current + 1);
      }
    } catch (err) {
      setDeleteError(
        err.message || "Failed to delete product."
      );
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <section className="page">
      <h1>Products</h1>

      <div className="product-filters">
        <input
          type="text"
          placeholder="Search by product name or SKU"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value);
            setPage(1);
          }}
        />

        <select
          value={supplierId}
          onChange={(event) => {
            setSupplierId(event.target.value);
            setPage(1);
          }}
        >
          <option value="">All suppliers</option>

          {suppliers.map((supplier) => (
            <option key={supplier.id} value={supplier.id}>
              {supplier.name}
            </option>
          ))}
        </select>

        <label>
          <input
            type="checkbox"
            checked={lowStock}
            onChange={(event) => {
              setLowStock(event.target.checked);
              setPage(1);
            }}
          />
          Low-stock products only
        </label>

        <select
          value={sortBy}
          onChange={(event) => {
            setSortBy(event.target.value);
            setPage(1);
          }}
        >
          <option value="">Default order</option>
          <option value="quantity">Sort by quantity</option>
          <option value="unit_price">Sort by unit price</option>
        </select>

        <select
          value={order}
          onChange={(event) => {
            setOrder(event.target.value);
            setPage(1);
          }}
        >
          <option value="asc">Ascending</option>
          <option value="desc">Descending</option>
        </select>

        <button type="button" onClick={resetFilters}>
          Clear filters
        </button>
      </div>

      <p>Total products: {total}</p>

      {deleteError && (
        <p className="error" role="alert">
          {deleteError}
        </p>
      )}

      {/* Loading, error and empty states */}

      {loading && (
        <LoadingState message="Loading products..." />
      )}

      {!loading && error && (
        <ErrorMessage message={error} />
      )}

      {!loading && !error && products.length === 0 && (
        <EmptyState
          title="No products found"
          message="Try changing your filters or search criteria."
          actionLabel={isAdmin ? "Add Product" : undefined}
          onAction={
            isAdmin
              ? () => navigate("/products/add")
              : undefined
          }
        />
      )}

      {/* Display products */}

      {!loading && !error && products.length > 0 && (
        <div className="products-grid">
          {products.map((product) => (
            <div key={product.id}>
              <ProductCard
                product={product}
                isAdmin={isAdmin}
              />

              {isAdmin && (
                <button
                  type="button"
                  onClick={() => handleDelete(product)}
                  disabled={deletingId !== null}
                >
                  {deletingId === product.id
                    ? "Deleting..."
                    : "Delete Product"}
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}

      {!loading && !error && totalPages > 1 && (
        <div className="pagination">
          <button
            disabled={page === 1}
            onClick={() =>
              setPage((current) => current - 1)
            }
          >
            Previous
          </button>

          <span>
            Page {page} of {totalPages}
          </span>

          <button
            disabled={page >= totalPages}
            onClick={() =>
              setPage((current) => current + 1)
            }
          >
            Next
          </button>
        </div>
      )}
    </section>
  );
}

export default ProductsList;

