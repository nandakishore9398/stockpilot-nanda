
import { useEffect, useState } from "react";
import { getSuppliers } from "../services/api";
import { useAuth } from "../context/useAuth";

const EMPTY_INITIAL_VALUES = {};

function ProductForm({
  initialValues = EMPTY_INITIAL_VALUES,
  onSubmit,
  submitLabel = "Save Product",
  submitting = false,
  serverError = "",
}) {
  const { token } = useAuth();

  const [form, setForm] = useState(() => ({
    name: initialValues.name ?? "",
    sku: initialValues.sku ?? "",
    unit_price: initialValues.unit_price ?? "",
    quantity: initialValues.quantity ?? "",
    reorder_level: initialValues.reorder_level ?? "",
    supplier_id: initialValues.supplier_id ?? "",
  }));

  const [suppliers, setSuppliers] = useState([]);
  const [error, setError] = useState("");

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

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    if (!form.name.trim()) {
      setError("Product name is required.");
      return;
    }

    if (!/^[A-Z]{3}-\d{4}$/.test(form.sku.trim())) {
      setError("SKU must follow ABC-1234 format.");
      return;
    }

    if (
      form.unit_price === "" ||
      !Number.isFinite(Number(form.unit_price)) ||
      Number(form.unit_price) <= 0
    ) {
      setError("Unit price must be greater than zero.");
      return;
    }

    if (
      form.quantity === "" ||
      !Number.isInteger(Number(form.quantity)) ||
      Number(form.quantity) < 0
    ) {
      setError("Quantity must be a non-negative whole number.");
      return;
    }

    if (
      form.reorder_level === "" ||
      !Number.isInteger(Number(form.reorder_level)) ||
      Number(form.reorder_level) < 0
    ) {
      setError("Reorder level must be a non-negative whole number.");
      return;
    }

    const payload = {
      name: form.name.trim(),
      sku: form.sku.trim(),
      unit_price: Number(form.unit_price),
      quantity: Number(form.quantity),
      reorder_level: Number(form.reorder_level),
      supplier_id: form.supplier_id
        ? Number(form.supplier_id)
        : null,
    };

    try {
      await onSubmit(payload);
    } catch (err) {
      setError(err.message || "Failed to save product.");
    }
  }

  return (
    <form className="app-form" onSubmit={handleSubmit}>
      <label htmlFor="product-name">Product Name</label>
      <input
        id="product-name"
        name="name"
        value={form.name}
        onChange={handleChange}
        required
      />

      <label htmlFor="product-sku">SKU (ABC-1234)</label>
      <input
        id="product-sku"
        name="sku"
        value={form.sku}
        onChange={handleChange}
        placeholder="ABC-1234"
        required
      />

      <label htmlFor="product-price">Unit Price</label>
      <input
        id="product-price"
        name="unit_price"
        type="number"
        min="0.01"
        step="0.01"
        value={form.unit_price}
        onChange={handleChange}
        required
      />

      <label htmlFor="product-quantity">Quantity</label>
      <input
        id="product-quantity"
        name="quantity"
        type="number"
        min="0"
        step="1"
        value={form.quantity}
        onChange={handleChange}
        required
      />

      <label htmlFor="product-reorder">Reorder Level</label>
      <input
        id="product-reorder"
        name="reorder_level"
        type="number"
        min="0"
        step="1"
        value={form.reorder_level}
        onChange={handleChange}
        required
      />

      <label htmlFor="product-supplier">Supplier (Optional)</label>
      <select
        id="product-supplier"
        name="supplier_id"
        value={form.supplier_id}
        onChange={handleChange}
      >
        <option value="">No supplier</option>

        {suppliers.map((supplier) => (
          <option key={supplier.id} value={supplier.id}>
            {supplier.name}
          </option>
        ))}
      </select>

      {(error || serverError) && (
        <p className="error" role="alert">
          {error || serverError}
        </p>
      )}

      <button type="submit" disabled={submitting}>
        {submitting ? "Saving..." : submitLabel}
      </button>
    </form>
  );
}

export default ProductForm;

