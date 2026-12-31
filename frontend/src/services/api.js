
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

// Common API request handler
export async function apiRequest(
  endpoint,
  {
    method = "GET",
    body = null,
    headers = {},
    token = null,
    signal = undefined,
  } = {}
) {
  const requestHeaders = {
    ...headers,
  };

  if (body && !(body instanceof URLSearchParams)) {
    requestHeaders["Content-Type"] = "application/json";
  }

  if (token) {
    requestHeaders.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method,
    headers: requestHeaders,
    body:
      body instanceof URLSearchParams
        ? body
        : body
          ? JSON.stringify(body)
          : undefined,
    signal,
  });

  const contentType = response.headers.get("content-type");

  const data = contentType?.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    let message = "Request failed";

    if (typeof data === "object" && data !== null) {
      const detail = data.detail || data.message;

      if (Array.isArray(detail)) {
        message = detail.map((item) => item.msg).join(", ");
      } else if (detail) {
        message = detail;
      }
    } else if (data) {
      message = data;
    }

    throw new Error(message);
  }

  return data;
}

// GET: Paginated products with search and filters
export async function getProducts(params = {}, token) {
  const query = new URLSearchParams();

  if (params.search?.trim()) {
    query.append("search", params.search.trim());
  }

  if (params.supplier_id) {
    query.append("supplier_id", params.supplier_id);
  }

  if (params.low_stock !== undefined && params.low_stock !== null) {
    query.append("low_stock", params.low_stock);
  }

  if (params.sort_by) {
    query.append("sort_by", params.sort_by);
  }

  if (params.order) {
    query.append("order", params.order);
  }

  query.append("page", params.page ?? 1);
  query.append("size", params.size ?? 10);

  return apiRequest(`/products/?${query.toString()}`, {
    token,
  });
}

// GET: Single product
export async function getProductById(id, token) {
  return apiRequest(`/products/${id}`, {
    token,
  });
}

// POST: Create product
export async function createProduct(productData, token) {
  return apiRequest("/products/", {
    method: "POST",
    body: productData,
    token,
  });
}

// PUT: Update product
export async function updateProduct(id, productData, token) {
  return apiRequest(`/products/${id}`, {
    method: "PUT",
    body: productData,
    token,
  });
}

// DELETE: Delete product
export async function deleteProduct(id, token) {
  return apiRequest(`/products/${id}`, {
    method: "DELETE",
    token,
  });
}

// GET: Suppliers with optional search
export async function getSuppliers(token, params = {}) {
  const query = new URLSearchParams();

  if (params.search?.trim()) {
    query.append("search", params.search.trim());
  }

  const endpoint = query.toString()
    ? `/suppliers/?${query.toString()}`
    : "/suppliers/";

  return apiRequest(endpoint, {
    token,
    signal: params.signal,
  });
}

export { API_BASE_URL };

// POST: Create supplier
export async function createSupplier(supplierData, token) {
  return apiRequest("/suppliers/", {
    method: "POST",
    body: supplierData,
    token,
  });
}

// PUT: Update supplier
export async function updateSupplier(id, supplierData, token) {
  return apiRequest(`/suppliers/${id}`, {
    method: "PUT",
    body: supplierData,
    token,
  });
}

// DELETE: Delete supplier
export async function deleteSupplier(id, token) {
  return apiRequest(`/suppliers/${id}`, {
    method: "DELETE",
    token,
  });
}

// POST: Stock In
export async function stockIn(stockData, token) {
  return apiRequest("/stock/in", {
    method: "POST",
    body: stockData,
    token,
  });
}

// POST: Stock Out
export async function stockOut(stockData, token) {
  return apiRequest("/stock/out", {
    method: "POST",
    body: stockData,
    token,
  });
}

// POST: Manual Stock Adjustment (Admin only)
export async function createStockAdjustment(stockData, token) {
  return apiRequest("/stock-movements", {
    method: "POST",
    body: stockData,
    token,
  });
}

// GET: Stock Movement History with search and filters
export async function getStockMovements(params = {}, token) {
  const query = new URLSearchParams();

  query.append("skip", params.skip ?? 0);
  query.append("limit", params.limit ?? 20);

  if (params.product_id) {
    query.append("product_id", params.product_id);
  }

  if (params.supplier_id) {
    query.append("supplier_id", params.supplier_id);
  }

  if (params.search?.trim()) {
    query.append("search", params.search.trim());
  }

  if (params.movement_type) {
    query.append("movement_type", params.movement_type);
  }

  if (params.date_from) {
    query.append("date_from", params.date_from);
  }

  if (params.date_to) {
    query.append("date_to", params.date_to);
  }

  return apiRequest(`/stock-movements?${query.toString()}`, {
    token,
    signal: params.signal,
  });
}

// GET: Low-stock products report
export async function getLowStockProducts(params = {}, token) {
  const query = new URLSearchParams();

  query.append("page", params.page ?? 1);
  query.append("size", params.size ?? 50);

  return apiRequest(`/products/low-stock?${query.toString()}`, {
    token,
  });
}

// POST: Create customer order
export async function createOrder(orderData, token) {
  return apiRequest("/orders/", {
    method: "POST",
    body: orderData,
    token,
  });
}

// GET: All orders accessible to current user
export async function getOrders(token) {
  return apiRequest("/orders/", {
    token,
  });
}

// GET: Fetch a single order by ID
export async function getOrderById(orderId, token) {
  return apiRequest(`/orders/${orderId}`, {
    method: "GET",
    token,
  });
}

// PATCH: Update an existing order
export async function updateOrder(orderId, orderData, token) {
  return apiRequest(`/orders/${orderId}`, {
    method: "PATCH",
    body: orderData,
    token,
  });
}

// DELETE: Delete an existing order
export async function deleteOrder(orderId, token) {
  return apiRequest(`/orders/${orderId}`, {
    method: "DELETE",
    token,
  });
}
