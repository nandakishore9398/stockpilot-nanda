import { useState } from "react";
import { useNavigate } from "react-router-dom";
import products from "../../data/products";

function CreateOrder() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    customer_name: "",
    product_id: "",
    quantity: "",
  });

  const [error, setError] = useState("");

  function handleSubmit(e) {
    e.preventDefault();

    const product = products.find(
      (item) => item.id === Number(form.product_id)
    );

    if (!form.customer_name.trim() || !product) {
      setError("Enter a customer name and select a valid product.");
      return;
    }

    if (
      !Number.isInteger(Number(form.quantity)) ||
      Number(form.quantity) <= 0
    ) {
      setError("Quantity must be a positive whole number.");
      return;
    }

    if (Number(form.quantity) > product.quantity) {
      setError("Requested quantity exceeds available stock.");
      return;
    }

    setError("");
    alert("Order validated successfully. Demo only; not saved.");
    navigate("/products");
  }

  return (
    <section className="page">
      <h1>Create Order</h1>

      <form className="app-form" onSubmit={handleSubmit}>
        <label>Customer Name</label>
        <input
          value={form.customer_name}
          onChange={(e) =>
            setForm({ ...form, customer_name: e.target.value })
          }
          required
        />

        <label>Product</label>
        <select
          value={form.product_id}
          onChange={(e) =>
            setForm({ ...form, product_id: e.target.value })
          }
          required
        >
          <option value="">Select Product</option>
          {products.map((product) => (
            <option key={product.id} value={product.id}>
              {product.name} — Available: {product.quantity}
            </option>
          ))}
        </select>

        <label>Quantity</label>
        <input
          type="number"
          min="1"
          step="1"
          value={form.quantity}
          onChange={(e) =>
            setForm({ ...form, quantity: e.target.value })
          }
          required
        />

        {error && <p className="error">{error}</p>}

        <button type="submit">Create Order</button>
      </form>
    </section>
  );
}

export default CreateOrder;