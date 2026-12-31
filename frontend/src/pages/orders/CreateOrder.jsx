
import { useEffect, useState } from "react";

import { useAuth } from "../../context/useAuth";

import {
  getProducts,
  createOrder,
} from "../../services/api";

import LoadingState from "../../components/LoadingState";
import ErrorMessage from "../../components/ErrorMessage";
import EmptyState from "../../components/EmptyState";

const createEmptyItem = () => ({
  product_id: "",
  quantity: "",
});

function CreateOrder() {
  const { token } = useAuth();

  const [products, setProducts] = useState([]);

  const [customerName, setCustomerName] = useState("");
  const [items, setItems] = useState([createEmptyItem()]);

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [createdOrder, setCreatedOrder] = useState(null);

  // Fetch available products.
  useEffect(() => {
    let isActive = true;

    async function fetchProducts() {
      try {
        setLoading(true);
        setError("");

        const data = await getProducts(
          { page: 1, size: 50 },
          token
        );

        if (isActive) {
          setProducts(data.items || []);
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
  }, [token]);

  function handleItemChange(index, field, value) {
    setItems((current) =>
      current.map((item, itemIndex) =>
        itemIndex === index
          ? { ...item, [field]: value }
          : item
      )
    );
  }

  function addItem() {
    setItems((current) => [
      ...current,
      createEmptyItem(),
    ]);
  }

  function removeItem(index) {
    setItems((current) =>
      current.filter((_, itemIndex) => itemIndex !== index)
    );
  }

  function getSelectedProduct(productId) {
    return products.find(
      (product) => product.id === Number(productId)
    );
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setSuccess("");
    setCreatedOrder(null);

    if (!customerName.trim()) {
      setError("Customer name is required.");
      return;
    }

    if (items.length === 0) {
      setError("Add at least one product.");
      return;
    }

    const productIds = items.map((item) =>
      Number(item.product_id)
    );

    if (
      items.some((item) => !item.product_id) ||
      productIds.some((id) => !products.some(
        (product) => product.id === id
      ))
    ) {
      setError("Select a valid product for every order item.");
      return;
    }

    if (new Set(productIds).size !== productIds.length) {
      setError("Duplicate products are not allowed.");
      return;
    }

    for (const item of items) {
      const quantity = Number(item.quantity);
      const product = getSelectedProduct(item.product_id);

      if (
        !Number.isInteger(quantity) ||
        quantity <= 0
      ) {
        setError("Every product quantity must be a positive whole number.");
        return;
      }

      if (quantity > product.quantity) {
        setError(
          `Insufficient stock for ${product.name}. Available: ${product.quantity}.`
        );
        return;
      }
    }

    const orderData = {
      customer_name: customerName.trim(),
      items: items.map((item) => ({
        product_id: Number(item.product_id),
        quantity: Number(item.quantity),
      })),
    };

    try {
      setSubmitting(true);

      const response = await createOrder(orderData, token);

      setCreatedOrder(response);
      setSuccess("Order created successfully.");

      setCustomerName("");
      setItems([createEmptyItem()]);

      // Refresh available quantities.
      const updatedProducts = await getProducts(
        { page: 1, size: 50 },
        token
      );

      setProducts(updatedProducts.items || []);
    } catch (err) {
      setError(err.message || "Failed to create order.");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <section className="page">
        <h1>Create Order</h1>
        <LoadingState message="Loading available products..." />
      </section>
    );
  }

  if (error && products.length === 0) {
    return (
      <section className="page">
        <h1>Create Order</h1>
        <ErrorMessage message={error} />
      </section>
    );
  }

  if (products.length === 0) {
    return (
      <section className="page">
        <h1>Create Order</h1>

        <EmptyState
          title="No products available"
          message="Add products before creating an order."
        />
      </section>
    );
  }

  return (
    <section className="page">
      <h1>Create Order</h1>

      {error && <ErrorMessage message={error} />}

      {success && (
        <p className="success" role="status">
          {success}
        </p>
      )}

      {createdOrder && (
        <div className="product-card">
          <h2>Order Confirmation</h2>

          <p>
            <strong>Order ID:</strong> {createdOrder.id}
          </p>

          <p>
            <strong>Customer:</strong>{" "}
            {createdOrder.customer_name}
          </p>

          <p>
            <strong>Total:</strong> INR{" "}
            {Number(createdOrder.total).toLocaleString("en-IN")}
          </p>

          <p>
            <strong>Status:</strong> {createdOrder.status}
          </p>
        </div>
      )}

      <form className="app-form" onSubmit={handleSubmit}>
        <label htmlFor="customer-name">
          Customer Name
        </label>

        <input
          id="customer-name"
          type="text"
          value={customerName}
          onChange={(event) =>
            setCustomerName(event.target.value)
          }
          maxLength={100}
          required
        />

        <h2>Order Items</h2>

        {items.map((item, index) => {
          const selectedProduct = getSelectedProduct(
            item.product_id
          );

          return (
            <div className="product-card" key={index}>
              <h3>Product {index + 1}</h3>

              <label htmlFor={`product-${index}`}>
                Select Product
              </label>

              <select
                id={`product-${index}`}
                value={item.product_id}
                onChange={(event) =>
                  handleItemChange(
                    index,
                    "product_id",
                    event.target.value
                  )
                }
                required
              >
                <option value="">Select Product</option>

                {products.map((product) => (
                  <option
                    key={product.id}
                    value={product.id}
                    disabled={
                      items.some(
                        (otherItem, otherIndex) =>
                          otherIndex !== index &&
                          Number(otherItem.product_id) === product.id
                      )
                    }
                  >
                    {product.name} — SKU: {product.sku} —
                    Available: {product.quantity}
                  </option>
                ))}
              </select>

              {selectedProduct && (
                <p>
                  Available stock: {selectedProduct.quantity}
                </p>
              )}

              <label htmlFor={`quantity-${index}`}>
                Quantity
              </label>

              <input
                id={`quantity-${index}`}
                type="number"
                min="1"
                step="1"
                value={item.quantity}
                onChange={(event) =>
                  handleItemChange(
                    index,
                    "quantity",
                    event.target.value
                  )
                }
                required
              />

              {items.length > 1 && (
                <button
                  type="button"
                  onClick={() => removeItem(index)}
                  disabled={submitting}
                >
                  Remove Product
                </button>
              )}
            </div>
          );
        })}

        <button
          type="button"
          onClick={addItem}
          disabled={submitting}
        >
          Add Another Product
        </button>

        <button type="submit" disabled={submitting}>
          {submitting ? "Creating Order..." : "Create Order"}
        </button>
      </form>
    </section>
  );
}

export default CreateOrder;

