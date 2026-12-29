
import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";

import { apiRequest } from "../../services/api";
import "./Auth.css";

function Login() {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();

    setError("");

    if (!email.includes("@")) {
      setError("Enter a valid email address.");
      return;
    }

    if (!password) {
      setError("Enter your password.");
      return;
    }

    setLoading(true);

    try {
      const formData = new URLSearchParams();
      formData.append("username", email.trim());
      formData.append("password", password);

      const response = await apiRequest("/auth/login", {
        method: "POST",
        body: formData,
      });

      if (response.otp_required) {
        sessionStorage.setItem(
          "stockpilot_pending_email",
          email.trim()
        );

        navigate("/verify-otp");
      } else {
        setError(
          "Unexpected login response. Please try again."
        );
      }
    } catch (err) {
      setError(err.message || "Login failed. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="auth-page">
      <div className="auth-card">

        <div className="auth-brand">
          <div className="auth-logo">S</div>

          <h1>StockPilot</h1>

          <p className="auth-subtitle">
            Inventory management made simple.
            <br />
            Sign in to access your dashboard.
          </p>
        </div>

        <form className="auth-form" onSubmit={handleSubmit}>

          <label htmlFor="email">Email Address</label>

          <input
            id="email"
            type="email"
            placeholder="Enter your email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoComplete="username"
            required
          />

          <label htmlFor="password">Password</label>

          <input
            id="password"
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password"
            required
          />

          {error && (
            <p className="auth-error" role="alert">
              {error}
            </p>
          )}

          <button
            className="auth-button"
            type="submit"
            disabled={loading}
          >
            {loading ? "Signing in..." : "Continue"}
          </button>

        </form>

        <p className="auth-footer">
          Don't have an account?{" "}
          <Link to="/register">Register</Link>
        </p>

      </div>
    </section>
  );
}

export default Login;
