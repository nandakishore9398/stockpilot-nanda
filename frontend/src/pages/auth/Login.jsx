import { useState } from "react";
import { useNavigate } from "react-router-dom";

function Login() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  function handleSubmit(e) {
    e.preventDefault();

    if (!email.includes("@")) {
      setError("Enter a valid email address.");
      return;
    }

    if (password.length < 6) {
      setError("Password must contain at least 6 characters.");
      return;
    }

    setError("");
    navigate("/verify-otp");
  }

  return (
    <section className="page">
      <h1>Login</h1>

      <form className="app-form" onSubmit={handleSubmit}>
        <label>Email</label>
        <input type="email" value={email}
          onChange={(e) => setEmail(e.target.value)} required />

        <label>Password</label>
        <input type="password" value={password}
          onChange={(e) => setPassword(e.target.value)} required />

        {error && <p className="error">{error}</p>}

        <button type="submit">Continue</button>
      </form>
    </section>
  );
}

export default Login;