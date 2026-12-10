import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button, FormField } from "../../components";
import { strings } from "../../content/strings";
import { apiRequest } from "../../api/client";
import { useAuth } from "./AuthContext";
import { AuthLayout } from "./AuthLayout";

export function RegisterPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [city, setCity] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = await apiRequest("auth/register", {
        method: "POST",
        body: JSON.stringify({ name, email, city, password }),
      });
      login(payload);
      navigate("/");
    } catch (err) {
      setError(err.message || strings.auth.genericError);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout
      title={strings.auth.registerTitle}
      subtitle={strings.auth.registerSubtitle}
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <FormField
          id="register-name"
          label={strings.auth.nameLabel}
          type="text"
          autoComplete="name"
          placeholder={strings.auth.namePlaceholder}
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
        />

        <FormField
          id="register-email"
          label={strings.auth.emailLabel}
          type="email"
          autoComplete="email"
          placeholder={strings.auth.emailPlaceholder}
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <FormField
          id="register-city"
          label={strings.auth.cityLabel}
          type="text"
          autoComplete="address-level2"
          placeholder={strings.auth.cityPlaceholder}
          value={city}
          onChange={(e) => setCity(e.target.value)}
        />

        <FormField
          id="register-password"
          label={strings.auth.passwordLabel}
          type="password"
          autoComplete="new-password"
          placeholder={strings.auth.passwordPlaceholder}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        {error ? (
          <p role="alert" className="text-sm text-danger font-medium">
            {error}
          </p>
        ) : null}

        <Button type="submit" loading={loading} className="w-full">
          {strings.auth.registerBtn}
        </Button>
      </form>

      <p className="text-sm text-center text-muted pt-2 border-t border-border">
        {strings.auth.haveAccountPrompt}{" "}
        <Link to="/login" className="text-accent font-medium hover:underline">
          {strings.auth.signInLink}
        </Link>
      </p>
    </AuthLayout>
  );
}
