
import { Navigate, Route, Routes } from "react-router-dom";

import Layout from "./layouts/Layout";
import ProtectedRoute from "./components/ProtectedRoute";

import Login from "./pages/auth/Login";
import VerifyOTP from "./pages/auth/VerifyOTP";
import Register from "./pages/auth/Register";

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

      {/* Protected application routes */}
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route
            path="/"
            element={<Navigate to="/products" replace />}
          />

          <Route path="/products" element={<ProductsList />} />
          <Route path="/products/add" element={<AddProduct />} />
          <Route path="/products/edit/:id" element={<EditProduct />} />

          <Route path="/suppliers" element={<Suppliers />} />

          <Route path="/stock" element={<StockMovement />} />

          <Route path="/orders/create" element={<CreateOrder />} />

          <Route
            path="/dashboard/low-stock"
            element={<LowStockDashboard />}
          />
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
