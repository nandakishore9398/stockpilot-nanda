import { useState } from "react";

function StockMovement() {
  const [form, setForm] = useState({
    product_id: "",
    movement_type: "IN",
    quantity: "",
    notes: "",
  });

  const [error, setError] = useState("");

  function handleSubmit(e) {
    e.preventDefault();

    if (!form.product_id || Number(form.quantity) <= 0) {
      setError("Select a product and enter a quantity greater than zero.");
      return;
    }

    setError("");
    alert("Stock movement validated successfully. Demo only; not saved.");
  }

  return (
    <section className="page">
      <h1>Stock In / Out</h1>

      <form className="app-form" onSubmit={handleSubmit}>
        <label>Product ID</label>
        <input type="number" min="1" value={form.product_id}
          onChange={(e) => setForm({ ...form, product_id: e.target.value })}
          required />

        <label>Movement Type</label>
        <select value={form.movement_type}
          onChange={(e) => setForm({ ...form, movement_type: e.target.value })}>
          <option value="IN">Stock In</option>
          <option value="OUT">Stock Out</option>
          <option value="ADJUSTMENT">Adjustment</option>
        </select>

        <label>Quantity</label>
        <input type="number" min="1" value={form.quantity}
          onChange={(e) => setForm({ ...form, quantity: e.target.value })}
          required />

        <label>Notes</label>
        <textarea value={form.notes}
          onChange={(e) => setForm({ ...form, notes: e.target.value })} />

        {error && <p className="error">{error}</p>}

        <button type="submit">Record Movement</button>
      </form>
    </section>
  );
}

export default StockMovement;