import { useState } from "react";
import { useNavigate } from "react-router-dom";

function AddProduct() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    sku: "",
    unit_price: "",
    quantity: "",
    reorder_level: "",
  });

  const [error, setError] = useState("");

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  function handleSubmit(e) {
    e.preventDefault();

    if (!form.name.trim() || !/^[A-Z]{3}-\d{4}$/.test(form.sku)) {
      setError("Enter a product name and SKU in ABC-1234 format.");
      return;
    }

    if (
      Number(form.unit_price) <= 0 ||
      form.quantity === "" ||
      Number(form.quantity) < 0 ||
      form.reorder_level === "" ||
      Number(form.reorder_level) < 0
    ) {
      setError("Enter a positive price and non-negative quantities.");
      return;
    }

    setError("");
    alert("Product validated successfully. Demo only; not saved.");
    navigate("/products");
  }

  return (
    <section className="page">
      <h1>Add Product</h1>

      <form className="app-form" onSubmit={handleSubmit}>
        <label>Product Name</label>
        <input name="name" value={form.name} onChange={handleChange} required />

        <label>SKU (ABC-1234)</label>
        <input name="sku" value={form.sku} onChange={handleChange} required />

        <label>Unit Price</label>
        <input name="unit_price" type="number" min="0.01" step="0.01"
          value={form.unit_price} onChange={handleChange} required />

        <label>Quantity</label>
        <input name="quantity" type="number" min="0"
          value={form.quantity} onChange={handleChange} required />

        <label>Reorder Level</label>
        <input name="reorder_level" type="number" min="0"
          value={form.reorder_level} onChange={handleChange} required />

        {error && <p className="error">{error}</p>}

        <button type="submit">Add Product</button>
      </form>
    </section>
  );
}

export default AddProduct;