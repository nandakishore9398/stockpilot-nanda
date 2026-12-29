
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { apiRequest } from "../../services/api";
import { useAuth } from "../../context/AuthContext";

import "./Auth.css";

function VerifyOTP() {
  const navigate = useNavigate();
  const { login } = useAuth();

  const [otp, setOtp] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [remainingSeconds, setRemainingSeconds] = useState(300);

  const [email] = useState(() =>
    sessionStorage.getItem("stockpilot_pending_email")
  );

  useEffect(() => {
    if (!email) {
      navigate("/login", { replace: true });
    }
  }, [email, navigate]);

  useEffect(() => {
    if (remainingSeconds <= 0) return;

    const timer = setTimeout(() => {
      setRemainingSeconds((previous) => previous - 1);
    }, 1000);

    return () => clearTimeout(timer);
  }, [remainingSeconds]);

  const minutes = Math.floor(remainingSeconds / 60);
  const seconds = remainingSeconds % 60;

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");

    if (!/^\d{6}$/.test(otp)) {
      setError("Enter a valid six-digit OTP.");
      return;
    }

    if (remainingSeconds <= 0) {
      setError("OTP expired. Please log in again.");
      return;
    }

    setLoading(true);

    try {
      const formData = new URLSearchParams();
      formData.append("username", email);
      formData.append("password", otp);

      const response = await apiRequest("/auth/verify-otp", {
        method: "POST",
        body: formData,
      });

      const currentUser = await apiRequest("/auth/me", {
        token: response.access_token,
      });

      sessionStorage.removeItem("stockpilot_pending_email");

      login(response.access_token, currentUser);

      navigate("/products", { replace: true });
    } catch (err) {
      setError(err.message || "OTP verification failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="auth-page">
      <div className="auth-card">

        <div className="auth-brand">
          <div className="auth-logo">S</div>

          <h1>Verify Your Identity</h1>

          <p className="auth-subtitle">
            Enter the six-digit OTP generated during login
            to securely access StockPilot.
          </p>
        </div>

        <div
          className={`otp-timer ${
            remainingSeconds <= 0 ? "expired" : ""
          }`}
        >
          {remainingSeconds <= 0
            ? "OTP expired"
            : `Time remaining: ${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`}
        </div>

        <form className="auth-form" onSubmit={handleSubmit}>

          <label htmlFor="otp">
            One-Time Password
          </label>

          <input
            id="otp"
            className="otp-input"
            type="text"
            inputMode="numeric"
            maxLength={6}
            value={otp}
            onChange={(e) =>
              setOtp(e.target.value.replace(/\D/g, ""))
            }
            placeholder="000000"
            autoComplete="one-time-code"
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
            disabled={loading || remainingSeconds <= 0}
          >
            {loading ? "Verifying..." : "Verify OTP"}
          </button>

        </form>

        <p className="auth-footer">
          Secure authentication powered by StockPilot.
        </p>

      </div>
    </section>
  );
}

export default VerifyOTP;
