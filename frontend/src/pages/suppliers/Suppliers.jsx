
import { useCallback, useEffect, useMemo, useState } from "react";

import { useAuth } from "../../context/useAuth";
import {
  getSuppliers,
  createSupplier,
  updateSupplier,
  deleteSupplier,
} from "../../services/api";

import LoadingState from "../../components/LoadingState";
import ErrorMessage from "../../components/ErrorMessage";
import EmptyState from "../../components/EmptyState";

const initialForm = {
  name: "",
  email: "",
  phone: "",
  address: "",
};

function Suppliers() {
  const { token, user } = useAuth();
  const isAdmin = user?.role === "admin";

  const [suppliers, setSuppliers] = useState([]);
  const [form, setForm] = useState(initialForm);

  const [editingId, setEditingId] = useState(null);
  const [search, setSearch] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Fetch suppliers with optional search and cancellation
  const fetchSuppliers = useCallback(
    async (searchTerm = "", signal) => {
      try {
        setLoading(true);
        setError("");

        const data = await getSuppliers(token, {
          search: searchTerm,
          signal,
        });

        if (!signal?.aborted) {
          setSuppliers(data);
        }
      } catch (err) {
        if (err.name !== "AbortError" && !signal?.aborted) {
          setError(err.message || "Failed to load suppliers.");
        }
      } finally {
        if (!signal?.aborted) {
          setLoading(false);
        }
      }
    },
    [token]
  );

  // Debounced search with request cancellation
  useEffect(() => {
  if (!token) return;

  const controller = new AbortController();

  const timeoutId = setTimeout(() => {
    fetchSuppliers(search.trim(), controller.signal);
  }, 300);

  return () => {
    clearTimeout(timeoutId);
    controller.abort();
  };
  }, [token, search, refreshKey, fetchSuppliers]);

  // Prepare supplier display data
  const supplierCards = useMemo(() => {
    return suppliers.map((supplier) => ({
      ...supplier,
      displayEmail: supplier.email || "Not provided",
      displayPhone: supplier.phone || "Not provided",
      displayAddress: supplier.address || "Not provided",
    }));
  }, [suppliers]);

  function handleSearchChange(event) {
    setSearch(event.target.value);
    setLoading(true);
    setError("");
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
    setEditingId(null);
    setError("");
    setSuccess("");
  }

  function handleEdit(supplier) {
    setEditingId(supplier.id);

    setForm({
      name: supplier.name || "",
      email: supplier.email || "",
      phone: supplier.phone || "",
      address: supplier.address || "",
    });

    setError("");
    setSuccess("");
  }

  async function handleSubmit(event) {
    event.preventDefault();

    if (!isAdmin) return;

    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      const supplierData = {
        name: form.name.trim(),
        address: form.address.trim(),
        email: form.email.trim() || null,
        phone: form.phone.trim() || null,
      };

      if (editingId) {
        await updateSupplier(editingId, supplierData, token);
        setSuccess("Supplier updated successfully.");
      } else {
        await createSupplier(supplierData, token);
        setSuccess("Supplier created successfully.");
      }

      setForm(initialForm);
      setEditingId(null);

      setRefreshKey((current) => current + 1);
    } catch (err) {
      setError(err.message || "Failed to save supplier.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDelete(supplier) {
    if (!isAdmin) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete "${supplier.name}"?`
    );

    if (!confirmed) return;

    try {
      setError("");
      setSuccess("");

      await deleteSupplier(supplier.id, token);

      setSuppliers((current) =>
        current.filter((item) => item.id !== supplier.id)
      );

      setSuccess("Supplier deleted successfully.");

      if (editingId === supplier.id) {
        resetForm();
      }
    } catch (err) {
      setError(err.message || "Failed to delete supplier.");
    }
  }

  return (
    <section className="page">
      <h1>Suppliers</h1>

      {error && <ErrorMessage message={error} />}

      {success && (
        <p className="success" role="status">
          {success}
        </p>
      )}

      {isAdmin && (
        <form className="app-form" onSubmit={handleSubmit}>
          <h2>{editingId ? "Edit Supplier" : "Add Supplier"}</h2>

          <label htmlFor="supplier-name">Supplier Name</label>
          <input
            id="supplier-name"
            name="name"
            value={form.name}
            onChange={handleChange}
            maxLength={100}
            required
          />

          <label htmlFor="supplier-email">Email</label>
          <input
            id="supplier-email"
            name="email"
            type="email"
            value={form.email}
            onChange={handleChange}
          />

          <label htmlFor="supplier-phone">Phone</label>
          <input
            id="supplier-phone"
            name="phone"
            type="tel"
            value={form.phone}
            onChange={handleChange}
          />

          <label htmlFor="supplier-address">Address</label>
          <textarea
            id="supplier-address"
            name="address"
            value={form.address}
            onChange={handleChange}
            maxLength={255}
            required
          />

          <button type="submit" disabled={submitting}>
            {submitting
              ? "Saving..."
              : editingId
                ? "Update Supplier"
                : "Add Supplier"}
          </button>

          {editingId && (
            <button
              type="button"
              onClick={resetForm}
              disabled={submitting}
            >
              Cancel Edit
            </button>
          )}
        </form>
      )}

      <h2>Supplier List</h2>

      <div className="supplier-search">
        <label htmlFor="supplier-search">Search Suppliers</label>

        <input
          id="supplier-search"
          type="search"
          placeholder="Search suppliers..."
          value={search}
          onChange={handleSearchChange}
        />
      </div>

      {loading && <LoadingState message="Loading suppliers..." />}

      {!loading && !error && supplierCards.length === 0 && (
        <EmptyState
          title="No suppliers found"
          message={
            search
              ? "No suppliers match your search."
              : "There are currently no suppliers registered."
          }
        />
      )}

      {!loading && supplierCards.length > 0 && (
        <div className="products-grid">
          {supplierCards.map((supplier) => (
            <div className="product-card" key={supplier.id}>
              <h3>{supplier.name}</h3>

              <p>Email: {supplier.displayEmail}</p>
              <p>Phone: {supplier.displayPhone}</p>
              <p>Address: {supplier.displayAddress}</p>

              {isAdmin && (
                <>
                  <button
                    type="button"
                    onClick={() => handleEdit(supplier)}
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(supplier)}
                  >
                    Delete
                  </button>
                </>
              )}
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

export default Suppliers;
