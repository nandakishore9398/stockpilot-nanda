
import { Navigate, Route, Routes } from "react-router-dom";

import Layout from "./layouts/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import RoleBasedRoute from "./components/RoleBasedRoute";
import OrdersList from "./pages/orders/OrdersList";
import Login from "./pages/auth/Login";
import VerifyOTP from "./pages/auth/VerifyOTP";
import Register from "./pages/auth/Register";
import EditOrder from "./pages/orders/EditOrder";
import ProductsList from "./pages/products/ProductsList";
import AddProduct from "./pages/products/AddProduct";
import EditProduct from "./pages/products/EditProduct";

import Suppliers from "./pages/suppliers/Suppliers";
import StockMovement from "./pages/stock/StockMovement";
import CreateOrder from "./pages/orders/CreateOrder";
import LowStockDashboard from "./pages/dashboard/LowStockDashboard";

function App() {
  return (
    <Routes>
      {/* Public authentication routes */}
      <Route path="/login" element={<Login />} />
      <Route path="/verify-otp" element={<VerifyOTP />} />
      <Route path="/register" element={<Register />} />

      {/* Authenticated application routes */}
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route
            path="/"
            element={<Navigate to="/products" replace />}
          />

          {/* Admin and Staff */}
          <Route path="/products" element={<ProductsList />} />
          <Route path="/suppliers" element={<Suppliers />} />
          <Route path="/stock" element={<StockMovement />} />
          <Route path="/orders" element={<OrdersList />} />
          <Route path="/orders/create" element={<CreateOrder />} />
          <Route path="/orders/edit/:id" element={<EditOrder />} />
          <Route
            path="/dashboard/low-stock"
            element={<LowStockDashboard />}
          />

          {/* Admin only */}
          <Route element={<RoleBasedRoute allowedRoles={["admin"]} />}>
            <Route path="/products/add" element={<AddProduct />} />
            <Route path="/products/edit/:id" element={<EditProduct />} />
          </Route>
        </Route>
      </Route>

      {/* Unknown routes */}
      <Route
        path="*"
        element={<Navigate to="/products" replace />}
      />
    </Routes>
  );
}

export default App;
