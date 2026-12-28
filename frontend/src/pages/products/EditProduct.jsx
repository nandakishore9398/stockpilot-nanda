import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import products from "../../data/products";

function EditProduct() {
  const { id } = useParams();
  const navigate = useNavigate();

  const product = products.find((item) => item.id === Number(id));

  const [form, setForm] = useState(() => ({
    name: product?.name || "",
    sku: product?.sku || "",
    unit_price: product?.unit_price ?? "",
    quantity: product?.quantity ?? "",
    reorder_level: product?.reorder_level ?? "",
  }));

  const [error, setError] = useState("");

  if (!product) {
    return <section className="page"><h1>Product not found</h1></section>;
  }

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  function handleSubmit(e) {
    e.preventDefault();

    if (!form.name.trim() || !/^[A-Z]{3}-\d{4}$/.test(form.sku)) {
      setError("Enter a valid product name and SKU.");
      return;
    }

    if (
      Number(form.unit_price) <= 0 ||
      form.quantity === "" ||
      Number(form.quantity) < 0 ||
      form.reorder_level === "" ||
      Number(form.reorder_level) < 0
    ) {
      setError("Enter valid price and quantity values.");
      return;
    }

    setError("");
    alert("Product validated successfully. Demo only; not saved.");
    navigate("/products");
  }

  return (
    <section className="page">
      <h1>Edit Product</h1>

      <form className="app-form" onSubmit={handleSubmit}>
        <label>Product Name</label>
        <input name="name" value={form.name} onChange={handleChange} required />

        <label>SKU</label>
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

        <button type="submit">Save Changes</button>
      </form>
    </section>
  );
}

export default EditProduct;