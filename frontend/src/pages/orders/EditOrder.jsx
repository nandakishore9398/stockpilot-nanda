
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { useAuth } from "../../context/useAuth";

import {
  getOrderById,
  getProducts,
  updateOrder,
} from "../../services/api";

import LoadingState from "../../components/LoadingState";
import ErrorMessage from "../../components/ErrorMessage";
import EmptyState from "../../components/EmptyState";

const createEmptyItem = () => ({
  product_id: "",
  quantity: "",
});

function EditOrder() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { token } = useAuth();

  const [order, setOrder] = useState(null);
  const [products, setProducts] = useState([]);

  const [customerName, setCustomerName] = useState("");
  const [items, setItems] = useState([createEmptyItem()]);

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [error, setError] = useState("");

  // Fetch the existing order and available products.
  useEffect(() => {
    let isActive = true;

    async function fetchData() {
      try {
        setLoading(true);
        setError("");

        const [orderData, productData] = await Promise.all([
          getOrderById(id, token),
          getProducts({ page: 1, size: 50 }, token),
        ]);

        if (!isActive) return;

        setOrder(orderData);
        setProducts(productData.items || []);

        setCustomerName(orderData.customer_name);

        setItems(
          orderData.items.map((item) => ({
            product_id: String(item.product_id),
            quantity: String(item.quantity),
          }))
        );
      } catch (err) {
        if (isActive) {
          setError(err.message || "Failed to load order.");
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    }

    if (token && id) {
      fetchData();
    }

    return () => {
      isActive = false;
    };
  }, [id, token]);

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

  if (!customerName.trim()) {
    setError("Customer name is required.");
    return;
  }

  if (items.length === 0) {
    setError("An order must contain at least one product.");
    return;
  }

  if (
    items.some(
      (item) =>
        !item.product_id ||
        !item.quantity ||
        Number(item.quantity) <= 0
    )
  ) {
    setError("Please complete all product and quantity fields.");
    return;
  }

  const productIds = items.map((item) =>
    Number(item.product_id)
  );

  if (
    productIds.some(
      (productId) =>
        !Number.isInteger(productId) || productId <= 0
    )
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

    if (!Number.isInteger(quantity) || quantity <= 0) {
      setError("Every quantity must be a positive whole number.");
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

    await updateOrder(id, orderData, token);

    navigate("/orders", {
      state: {
        successMessage: `Order #${id} updated successfully.`,
      },
    });
  } catch (err) {
    setError(err.message || "Failed to update order.");
  } finally {
    setSubmitting(false);
  }
}


  if (loading) {
    return (
      <section className="page">
        <h1>Edit Order</h1>
        <LoadingState message="Loading order details..." />
      </section>
    );
  }

  if (error && !order) {
    return (
      <section className="page">
        <h1>Edit Order</h1>
        <ErrorMessage message={error} />

        <button type="button" onClick={() => navigate("/orders")}>
          Back to Orders
        </button>
      </section>
    );
  }

  if (!order) {
    return (
      <section className="page">
        <EmptyState
          title="Order not found"
          message="The requested order could not be found."
        />
      </section>
    );
  }

  return (
    <section className="page">
      <h1>Edit Order #{order.id}</h1>

      {error && <ErrorMessage message={error} />}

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
          disabled={submitting}
        />

        <h2>Order Items</h2>

        {items.map((item, index) => {
          const selectedProduct = getSelectedProduct(
            item.product_id
          );

          const productExistsInList = products.some(
            (product) => product.id === Number(item.product_id)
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
                disabled={submitting}
              >
                <option value="">Select Product</option>

                {!productExistsInList && item.product_id && (
                  <option value={item.product_id}>
                    Product ID: {item.product_id}
                  </option>
                )}

                {products.map((product) => (
                  <option
                    key={product.id}
                    value={product.id}
                    disabled={items.some(
                      (otherItem, otherIndex) =>
                        otherIndex !== index &&
                        Number(otherItem.product_id) === product.id
                    )}
                  >
                    {product.name} — SKU: {product.sku}
                  </option>
                ))}
              </select>

              {selectedProduct && (
                <p>
                  Selected product: {selectedProduct.name}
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
                disabled={submitting}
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
          {submitting ? "Updating Order..." : "Save Changes"}
        </button>

        <button
          type="button"
          onClick={() => navigate("/orders")}
          disabled={submitting}
        >
          Cancel
        </button>
      </form>
    </section>
  );
}

export default EditOrder;
