
import { useCallback, useEffect, useState } from "react";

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

function StockMovement() {
  const { token, user } = useAuth();
  const isAdmin = user?.role === "admin";

  const [products, setProducts] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [movements, setMovements] = useState([]);

  const [form, setForm] = useState(initialForm);

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Fetch all products, suppliers and movement history.
  const fetchInitialData = useCallback(async () => {
    try {
      const [productData, supplierData, movementData] =
        await Promise.all([
          getProducts({ page: 1, size: 50 }, token),
          getSuppliers(token),
          getStockMovements({ skip: 0, limit: 20 }, token),
        ]);

      setProducts(productData.items || []);
      setSuppliers(supplierData);
      setMovements(movementData);
    } catch (err) {
      setError(err.message || "Failed to load stock information.");
    } finally {
      setLoading(false);
    }
  }, [token]);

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

  // Refresh movement history after a stock operation.
  async function refreshMovements() {
    const data = await getStockMovements(
      { skip: 0, limit: 20 },
      token
    );

    setMovements(data);
  }

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value,
    }));
  }

  function resetForm() {
    setForm(initialForm);
    setError("");
    setSuccess("");
  }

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
      (form.movement_type !== "ADJUSTMENT" && quantity === 0)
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

      await Promise.all([
        refreshMovements(),
        fetchProductsAgain(),
      ]);
    } catch (err) {
      setError(err.message || "Failed to record stock movement.");
    } finally {
      setSubmitting(false);
    }
  }

  async function fetchProductsAgain() {
    const data = await getProducts(
      { page: 1, size: 50 },
      token
    );

    setProducts(data.items || []);
  }

  function getProductName(productId) {
    const product = products.find(
      (item) => item.id === productId
    );

    return product
      ? product.name
      : `Product #${productId}`;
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
        <form className="app-form" onSubmit={handleSubmit}>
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
              <option key={product.id} value={product.id}>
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
            min={form.movement_type === "ADJUSTMENT" ? "0" : "1"}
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
              <option key={supplier.id} value={supplier.id}>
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
            {submitting
              ? "Recording..."
              : "Record Movement"}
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

      <h2>Stock Movement History</h2>

      {loading && (
        <LoadingState message="Loading stock information..." />
      )}

      {!loading && movements.length === 0 && (
        <EmptyState
          title="No stock movements found"
          message="Stock movement records will appear here."
        />
      )}

      {!loading && movements.length > 0 && (
        <div className="products-grid">
          {movements.map((movement) => (
            <div className="product-card" key={movement.id}>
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
                <strong>Reason:</strong> {movement.reason}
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
      )}
    </section>
  );
}

export default StockMovement;
