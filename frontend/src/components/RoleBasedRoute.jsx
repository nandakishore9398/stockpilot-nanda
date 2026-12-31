
import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../context/useAuth";

function RoleBasedRoute({ allowedRoles }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <section className="page">
        <p>Checking permissions...</p>
      </section>
    );
  }

  if (!user || !allowedRoles.includes(user.role)) {
    return <Navigate to="/products" replace />;
  }

  return <Outlet />;
}

export default RoleBasedRoute;

