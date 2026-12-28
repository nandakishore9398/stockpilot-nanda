import { useState } from "react";
import { useNavigate } from "react-router-dom";

function VerifyOTP() {
  const navigate = useNavigate();
  const [otp, setOtp] = useState("");
  const [error, setError] = useState("");

  function handleSubmit(e) {
    e.preventDefault();

    if (!/^\d{6}$/.test(otp)) {
      setError("OTP must contain exactly 6 digits.");
      return;
    }

    setError("");
    navigate("/products");
  }

  return (
    <section className="page">
      <h1>Verify OTP</h1>

      <form className="app-form" onSubmit={handleSubmit}>
        <label>6-digit OTP</label>
        <input
          type="text"
          inputMode="numeric"
          maxLength="6"
          value={otp}
          onChange={(e) => setOtp(e.target.value.replace(/\D/g, ""))}
          required
        />

        {error && <p className="error">{error}</p>}

        <button type="submit">Verify</button>
      </form>
    </section>
  );
}

export default VerifyOTP;