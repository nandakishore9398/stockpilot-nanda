
import { useEffect, useState } from "react";

import { AuthContext } from "./AuthContextValue";
import { apiRequest } from "../services/api";

export function AuthProvider({ children }) {
  const [token, setToken] = useState(
    () => localStorage.getItem("stockpilot_token")
  );

  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Restore authentication after page refresh.
  useEffect(() => {
    let cancelled = false;

    async function restoreAuthentication() {
      if (!token) {
        setUser(null);
        setLoading(false);
        return;
      }

      setLoading(true);

      try {
        const currentUser = await apiRequest("/auth/me", {
          token,
        });

        if (!cancelled) {
          setUser(currentUser);
        }
      } catch {
        if (!cancelled) {
          if (
            localStorage.getItem("stockpilot_token") === token
          ) {
            localStorage.removeItem("stockpilot_token");
          }

          setToken(null);
          setUser(null);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    restoreAuthentication();

    return () => {
      cancelled = true;
    };
  }, [token]);

  // Complete authentication after OTP verification.
  function login(accessToken, currentUser) {
    localStorage.setItem("stockpilot_token", accessToken);

    setToken(accessToken);
    setUser(currentUser);
    setLoading(false);
  }

  // Clear authentication.
  function logout() {
    localStorage.removeItem("stockpilot_token");

    setToken(null);
    setUser(null);
    setLoading(false);
  }

  const value = {
    token,
    user,
    isAuthenticated: Boolean(token && user),
    loading,
    login,
    logout,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}
