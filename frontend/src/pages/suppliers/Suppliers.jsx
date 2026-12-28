import { useState } from "react";

function Suppliers() {
  const [suppliers, setSuppliers] = useState([
    { id: 1, name: "ABC Electronics", email: "abc@example.com", phone: "9876543210" },
    { id: 2, name: "Global Supplies", email: "global@example.com", phone: "9876543211" },
  ]);

  const [form, setForm] = useState({
    name: "",
    email: "",
    phone: "",
  });

  const [error, setError] = useState("");

  function handleSubmit(e) {
    e.preventDefault();

    if (!form.name.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) {
      setError("Enter a supplier name and valid email.");
      return;
    }

    if (!/^\d{10}$/.test(form.phone)) {
      setError("Phone number must contain 10 digits.");
      return;
    }

    setSuppliers([
      ...suppliers,
      { id: Date.now(), ...form },
    ]);

    setForm({ name: "", email: "", phone: "" });
    setError("");
  }

  return (
    <section className="page">
      <h1>Suppliers</h1>

      <form className="app-form" onSubmit={handleSubmit}>
        <label>Supplier Name</label>
        <input
          value={form.name}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
          required
        />

        <label>Email</label>
        <input
          type="email"
          value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })}
          required
        />

        <label>Phone</label>
        <input
          type="tel"
          value={form.phone}
          onChange={(e) =>
            setForm({ ...form, phone: e.target.value.replace(/\D/g, "") })
          }
          maxLength="10"
          required
        />

        {error && <p className="error">{error}</p>}

        <button type="submit">Add Supplier</button>
      </form>

      <h2>Supplier List</h2>

      <div className="products-grid">
        {suppliers.map((supplier) => (
          <div className="product-card" key={supplier.id}>
            <h3>{supplier.name}</h3>
            <p>Email: {supplier.email}</p>
            <p>Phone: {supplier.phone}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

export default Suppliers;