
import { useCallback, useEffect, useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";

import { useAuth } from "../../context/useAuth";
import {
  getOrders,
  deleteOrder,
} from "../../services/api";

import LoadingState from "../../components/LoadingState";
import ErrorMessage from "../../components/ErrorMessage";
import EmptyState from "../../components/EmptyState";

function OrdersList() {
  const location = useLocation();
  const { token } = useAuth();
  const navigate = useNavigate();

  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [successMessage, setSuccessMessage] = useState(
    () => location.state?.successMessage || ""
  );
  const [deletingId, setDeletingId] = useState(null);

  const fetchOrders = useCallback(async () => {
    try {
      const data = await getOrders(token);
      setOrders(data);
      setError("");
    } catch (err) {
      setError(err.message || "Failed to load orders.");
    } finally {
      setLoading(false);
    }
  }, [token]);

  // Clear navigation state after capturing its success message.
  useEffect(() => {
    if (location.state?.successMessage) {
      navigate(location.pathname, {
        replace: true,
        state: null,
      });
    }
  }, [location.pathname, location.state, navigate]);

// Initial order loading
useEffect(() => {
  if (!token) return;

  const timeoutId = setTimeout(() => {
    fetchOrders();
  }, 0);

  return () => clearTimeout(timeoutId);
}, [token, fetchOrders]);

  async function handleRefresh() {
    setLoading(true);
    setError("");
    await fetchOrders();
  }

  function handleEdit(orderId) {
    navigate(`/orders/edit/${orderId}`);
  }

  async function handleDelete(orderId) {
    const confirmed = window.confirm(
      `Are you sure you want to delete Order #${orderId}? This action cannot be undone.`
    );

    if (!confirmed) return;

    try {
      setDeletingId(orderId);
      setActionError("");
      setSuccessMessage("");

      await deleteOrder(orderId, token);

      setOrders((previousOrders) =>
        previousOrders.filter((order) => order.id !== orderId)
      );

      setSuccessMessage(`Order #${orderId} deleted successfully.`);
    } catch (err) {
      setActionError(err.message || "Failed to delete order.");
    } finally {
      setDeletingId(null);
    }
  }

  function formatDate(date) {
    if (!date) return "N/A";

    return new Date(date).toLocaleString("en-IN");
  }

  function formatCurrency(amount) {
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
    }).format(Number(amount));
  }

  if (loading) {
    return <LoadingState message="Loading orders..." />;
  }

  if (error) {
    return (
      <div>
        <ErrorMessage message={error} />

        <button type="button" onClick={handleRefresh}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="orders-page">
      <div className="orders-header">
        <div>
          <h1>Orders Management</h1>
          <p>View and manage all accessible orders.</p>
        </div>

        <button type="button" onClick={handleRefresh}>
          Refresh Orders
        </button>
      </div>

      {successMessage && (
        <p className="success-message">{successMessage}</p>
      )}

      {actionError && (
        <ErrorMessage message={actionError} />
      )}

      {orders.length === 0 ? (
        <EmptyState
          title="No orders found"
          message="There are currently no orders available."
        />
      ) : (
        <>
          <div className="orders-summary">
            <h3>Total Orders: {orders.length}</h3>
          </div>

          <div className="orders-list">
            {orders.map((order) => (
              <div className="order-card" key={order.id}>
                <div className="order-card-header">
                  <h3>Order #{order.id}</h3>

                  <span
                    className={`order-status ${order.status?.toLowerCase()}`}
                  >
                    {order.status}
                  </span>
                </div>

                <div className="order-details">
                  <p>
                    <strong>Customer:</strong>{" "}
                    {order.customer_name}
                  </p>

                  <p>
                    <strong>Order Date:</strong>{" "}
                    {formatDate(order.created_at)}
                  </p>

                  <p>
                    <strong>Total:</strong>{" "}
                    {formatCurrency(order.total)}
                  </p>
                </div>

                <div className="order-items">
                  <h4>Ordered Products</h4>

                  <table>
                    <thead>
                      <tr>
                        <th>Product ID</th>
                        <th>Quantity</th>
                        <th>Price</th>
                      </tr>
                    </thead>

                    <tbody>
                      {order.items?.map((item) => (
                        <tr key={item.id}>
                          <td>{item.product_id}</td>
                          <td>{item.quantity}</td>
                          <td>{formatCurrency(item.price)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="order-actions">
                  <button
                    type="button"
                    onClick={() => handleEdit(order.id)}
                  >
                    Edit Order
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(order.id)}
                    disabled={deletingId === order.id}
                  >
                    {deletingId === order.id
                      ? "Deleting..."
                      : "Delete Order"}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

export default OrdersList;
