
import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";

import Layout from "./layouts/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import RoleBasedRoute from "./components/RoleBasedRoute";

// Lazy-loaded pages
const OrdersList = lazy(() => import("./pages/orders/OrdersList"));
const Login = lazy(() => import("./pages/auth/Login"));
const VerifyOTP = lazy(() => import("./pages/auth/VerifyOTP"));
const Register = lazy(() => import("./pages/auth/Register"));

const EditOrder = lazy(() => import("./pages/orders/EditOrder"));
const CreateOrder = lazy(() => import("./pages/orders/CreateOrder"));

const ProductsList = lazy(() => import("./pages/products/ProductsList"));
const AddProduct = lazy(() => import("./pages/products/AddProduct"));
const EditProduct = lazy(() => import("./pages/products/EditProduct"));

const Suppliers = lazy(() => import("./pages/suppliers/Suppliers"));
const StockMovement = lazy(() => import("./pages/stock/StockMovement"));

const LowStockDashboard = lazy(
  () => import("./pages/dashboard/LowStockDashboard")
);

function App() {
  return (
    <Suspense
      fallback={
        <div className="page-loading">
          Loading page...
        </div>
      }
    >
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
    </Suspense>
  );
}

export default App;
