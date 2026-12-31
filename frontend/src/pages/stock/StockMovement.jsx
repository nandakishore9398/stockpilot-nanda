import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";

import { useAuth } from "../../context/useAuth";

import {
  getProducts,
  getSuppliers,
  stockIn,
  stockOut,
  createStockAdjustment,
  getStockMovements,
} from "../../services/api";

import LoadingState from "../../components/LoadingState";
import ErrorMessage from "../../components/ErrorMessage";
import EmptyState from "../../components/EmptyState";

const initialForm = {
  product_id: "",
  movement_type: "IN",
  quantity: "",
  reason: "",
  supplier_id: "",
  notes: "",
};

const initialFilters = {
  search: "",
  movement_type: "",
  product_id: "",
  supplier_id: "",
  date_from: "",
  date_to: "",
};

const PAGE_SIZE = 20;

function StockMovement() {
  const { token, user } = useAuth();
  const isAdmin = user?.role === "admin";

  const [products, setProducts] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [movements, setMovements] = useState([]);

  const [form, setForm] = useState(initialForm);

  const [filters, setFilters] = useState(initialFilters);
  const [debouncedSearch, setDebouncedSearch] = useState("");

  const [page, setPage] = useState(0);
  const [hasMore, setHasMore] = useState(false);

  const [loading, setLoading] = useState(true);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [error, setError] = useState("");
  const [historyError, setHistoryError] = useState("");
  const [success, setSuccess] = useState("");

  const [refreshKey, setRefreshKey] = useState(0);

  // Derive date validation directly from the selected filters.
  const dateRangeError =
    filters.date_from &&
    filters.date_to &&
    filters.date_from > filters.date_to
      ? "Start date cannot be later than end date."
      : "";

  // Create a product ID-to-name lookup map.
  const productNameMap = useMemo(() => {
    return new Map(
      products.map((product) => [
        product.id,
        product.name,
      ])
    );
  }, [products]);

  // Load products and suppliers.
  const fetchInitialData = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const [productData, supplierData] = await Promise.all([
        getProducts(
          { page: 1, size: 50 },
          token
        ),
        getSuppliers(token),
      ]);

      setProducts(productData.items || []);
      setSuppliers(supplierData || []);
    } catch (err) {
      setError(
        err.message || "Failed to load stock information."
      );
    } finally {
      setLoading(false);
    }
  }, [token]);

  // Initial data loading.
  useEffect(() => {
    if (!token) return;

    let cancelled = false;

    Promise.resolve().then(() => {
      if (!cancelled) {
        fetchInitialData();
      }
    });

    return () => {
      cancelled = true;
    };
  }, [token, fetchInitialData]);

  // Debounce text search by 300 milliseconds.
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(filters.search.trim());
    }, 300);

    return () => clearTimeout(timer);
  }, [filters.search]);

  // Fetch movement history using all active filters.
  useEffect(() => {
    if (!token) return;

    if (dateRangeError) {
      return;
    }

    const controller = new AbortController();

    async function fetchMovements() {
      try {
        setHistoryLoading(true);
        setHistoryError("");

        const data = await getStockMovements(
          {
            skip: page * PAGE_SIZE,
            limit: PAGE_SIZE,
            search: debouncedSearch,
            movement_type: filters.movement_type,
            product_id: filters.product_id
              ? Number(filters.product_id)
              : undefined,
            supplier_id: filters.supplier_id
              ? Number(filters.supplier_id)
              : undefined,
            date_from: filters.date_from || undefined,
            date_to: filters.date_to || undefined,
            signal: controller.signal,
          },
          token
        );

        setMovements(data);
        setHasMore(data.length === PAGE_SIZE);
      } catch (err) {
        if (err.name === "AbortError") return;

        setHistoryError(
          err.message || "Failed to load movement history."
        );
      } finally {
        if (!controller.signal.aborted) {
          setHistoryLoading(false);
        }
      }
    }

    fetchMovements();

    return () => {
      controller.abort();
    };
  }, [
    token,
    page,
    debouncedSearch,
    filters.movement_type,
    filters.product_id,
    filters.supplier_id,
    filters.date_from,
    filters.date_to,
    dateRangeError,
    refreshKey,
  ]);

  // Refresh product information after stock changes.
  async function fetchProductsAgain() {
    const data = await getProducts(
      { page: 1, size: 50 },
      token
    );

    setProducts(data.items || []);
  }

  // Handle stock form changes.
  function handleChange(event) {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value,
    }));
  }

  // Handle filter changes.
  function handleFilterChange(event) {
    const { name, value } = event.target;

    setFilters((current) => ({
      ...current,
      [name]: value,
    }));

    setPage(0);
  }

  function resetFilters() {
    setFilters(initialFilters);
    setDebouncedSearch("");
    setPage(0);
  }

  function resetForm() {
    setForm(initialForm);
    setError("");
    setSuccess("");
  }

  // Record stock IN, OUT or ADJUSTMENT.
  async function handleSubmit(event) {
    event.preventDefault();

    if (
      !form.product_id ||
      form.quantity === "" ||
      !form.reason.trim()
    ) {
      setError("Complete all required fields.");
      return;
    }

    const quantity = Number(form.quantity);

    if (
      !Number.isInteger(quantity) ||
      quantity < 0 ||
      (form.movement_type !== "ADJUSTMENT" &&
        quantity === 0)
    ) {
      setError("Enter a valid quantity.");
      return;
    }

    if (
      form.movement_type === "ADJUSTMENT" &&
      !isAdmin
    ) {
      setError("Only administrators can adjust stock.");
      return;
    }

    const stockData = {
      product_id: Number(form.product_id),
      quantity,
      reason: form.reason.trim(),
      supplier_id: form.supplier_id
        ? Number(form.supplier_id)
        : null,
      notes: form.notes.trim() || null,
    };

    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      if (form.movement_type === "IN") {
        await stockIn(stockData, token);
        setSuccess("Stock added successfully.");
      } else if (form.movement_type === "OUT") {
        await stockOut(stockData, token);
        setSuccess("Stock removed successfully.");
      } else {
        await createStockAdjustment(
          {
            ...stockData,
            movement_type: "ADJUSTMENT",
          },
          token
        );

        setSuccess("Stock adjusted successfully.");
      }

      setForm(initialForm);

      await fetchProductsAgain();

      // Refresh history while preserving active filters.
      setPage(0);
      setRefreshKey((current) => current + 1);
    } catch (err) {
      setError(
        err.message || "Failed to record stock movement."
      );
    } finally {
      setSubmitting(false);
    }
  }

  function getProductName(productId) {
    return (
      productNameMap.get(productId) ||
      `Product #${productId}`
    );
  }

  function formatDate(value) {
    return new Date(value).toLocaleString();
  }

  return (
    <section className="page">
      <h1>Stock In / Out</h1>

      {error && <ErrorMessage message={error} />}

      {success && (
        <p className="success" role="status">
          {success}
        </p>
      )}

      {!loading && products.length === 0 && (
        <EmptyState
          title="No products available"
          message="Create a product before recording stock movements."
        />
      )}

      {!loading && products.length > 0 && (
        <form
          className="app-form"
          onSubmit={handleSubmit}
        >
          <h2>Record Stock Movement</h2>

          <label htmlFor="stock-product">
            Product
          </label>

          <select
            id="stock-product"
            name="product_id"
            value={form.product_id}
            onChange={handleChange}
            required
          >
            <option value="">Select a product</option>

            {products.map((product) => (
              <option
                key={product.id}
                value={product.id}
              >
                {product.name} — Current stock: {product.quantity}
              </option>
            ))}
          </select>

          <label htmlFor="movement-type">
            Movement Type
          </label>

          <select
            id="movement-type"
            name="movement_type"
            value={form.movement_type}
            onChange={handleChange}
          >
            <option value="IN">Stock In</option>
            <option value="OUT">Stock Out</option>

            {isAdmin && (
              <option value="ADJUSTMENT">
                Manual Adjustment
              </option>
            )}
          </select>

          <label htmlFor="stock-quantity">
            {form.movement_type === "ADJUSTMENT"
              ? "New Total Stock Quantity"
              : "Quantity"}
          </label>

          <input
            id="stock-quantity"
            name="quantity"
            type="number"
            min={
              form.movement_type === "ADJUSTMENT"
                ? "0"
                : "1"
            }
            step="1"
            value={form.quantity}
            onChange={handleChange}
            required
          />

          <label htmlFor="stock-reason">
            Reason
          </label>

          <input
            id="stock-reason"
            name="reason"
            type="text"
            value={form.reason}
            onChange={handleChange}
            maxLength={255}
            placeholder="Enter reason for movement"
            required
          />

          <label htmlFor="stock-supplier">
            Supplier (Optional)
          </label>

          <select
            id="stock-supplier"
            name="supplier_id"
            value={form.supplier_id}
            onChange={handleChange}
          >
            <option value="">No supplier selected</option>

            {suppliers.map((supplier) => (
              <option
                key={supplier.id}
                value={supplier.id}
              >
                {supplier.name}
              </option>
            ))}
          </select>

          <label htmlFor="stock-notes">
            Notes (Optional)
          </label>

          <textarea
            id="stock-notes"
            name="notes"
            value={form.notes}
            onChange={handleChange}
            maxLength={500}
          />

          <button type="submit" disabled={submitting}>
            {submitting ? "Recording..." : "Record Movement"}
          </button>

          <button
            type="button"
            onClick={resetForm}
            disabled={submitting}
          >
            Clear Form
          </button>
        </form>
      )}

      {loading && (
        <LoadingState message="Loading stock information..." />
      )}

      <h2>Stock Movement History</h2>

      {/* Movement filters */}
      <div className="app-form">
        <h3>Search and Filter Movements</h3>

        <label htmlFor="movement-search">
          Search
        </label>

        <input
          id="movement-search"
          type="search"
          name="search"
          placeholder="Search product, supplier, reason or notes..."
          value={filters.search}
          onChange={handleFilterChange}
        />

        <label htmlFor="history-movement-type">
          Movement Type
        </label>

        <select
          id="history-movement-type"
          name="movement_type"
          value={filters.movement_type}
          onChange={handleFilterChange}
        >
          <option value="">All Movement Types</option>
          <option value="IN">Stock In</option>
          <option value="OUT">Stock Out</option>
          <option value="ADJUSTMENT">Adjustment</option>
        </select>

        <label htmlFor="history-product">
          Product
        </label>

        <select
          id="history-product"
          name="product_id"
          value={filters.product_id}
          onChange={handleFilterChange}
        >
          <option value="">All Products</option>

          {products.map((product) => (
            <option
              key={product.id}
              value={product.id}
            >
              {product.name}
            </option>
          ))}
        </select>

        <label htmlFor="history-supplier">
          Supplier
        </label>

        <select
          id="history-supplier"
          name="supplier_id"
          value={filters.supplier_id}
          onChange={handleFilterChange}
        >
          <option value="">All Suppliers</option>

          {suppliers.map((supplier) => (
            <option
              key={supplier.id}
              value={supplier.id}
            >
              {supplier.name}
            </option>
          ))}
        </select>

        <label htmlFor="date-from">
          Date From
        </label>

        <input
          id="date-from"
          type="date"
          name="date_from"
          value={filters.date_from}
          onChange={handleFilterChange}
        />

        <label htmlFor="date-to">
          Date To
        </label>

        <input
          id="date-to"
          type="date"
          name="date_to"
          value={filters.date_to}
          onChange={handleFilterChange}
        />

        <button
          type="button"
          onClick={resetFilters}
        >
          Clear Filters
        </button>
      </div>

      {dateRangeError ? (
        <ErrorMessage message={dateRangeError} />
      ) : (
        historyError && (
          <ErrorMessage message={historyError} />
        )
      )}

      {historyLoading && !dateRangeError && (
        <LoadingState message="Loading movement history..." />
      )}

      {!historyLoading &&
        !historyError &&
        !dateRangeError &&
        movements.length === 0 && (
          <EmptyState
            title="No stock movements found"
            message="Try changing your search or filters."
          />
        )}

      {!historyLoading &&
        !historyError &&
        !dateRangeError &&
        movements.length > 0 && (
          <>
            <div className="products-grid">
              {movements.map((movement) => (
                <div
                  className="product-card"
                  key={movement.id}
                >
                  <h3>
                    {getProductName(movement.product_id)}
                  </h3>

                  <p>
                    <strong>Movement:</strong>{" "}
                    {movement.movement_type}
                  </p>

                  <p>
                    <strong>Quantity Change:</strong>{" "}
                    {movement.quantity_change > 0 ? "+" : ""}
                    {movement.quantity_change}
                  </p>

                  <p>
                    <strong>Reason:</strong>{" "}
                    {movement.reason}
                  </p>

                  <p>
                    <strong>Supplier ID:</strong>{" "}
                    {movement.supplier_id ?? "N/A"}
                  </p>

                  <p>
                    <strong>Notes:</strong>{" "}
                    {movement.notes || "N/A"}
                  </p>

                  <p>
                    <strong>Created At:</strong>{" "}
                    {formatDate(movement.created_at)}
                  </p>
                </div>
              ))}
            </div>

            <div className="pagination">
              <button
                type="button"
                disabled={page === 0 || historyLoading}
                onClick={() => setPage((current) => current - 1)}
              >
                Previous
              </button>

              <span>
                Page {page + 1}
              </span>

              <button
                type="button"
                disabled={!hasMore || historyLoading}
                onClick={() => setPage((current) => current + 1)}
              >
                Next
              </button>
            </div>
          </>
        )}
    </section>
  );
}

export default StockMovement;