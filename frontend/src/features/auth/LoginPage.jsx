import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Sparkles } from "lucide-react";
import { Button, FormField } from "../../components";
import { strings } from "../../content/strings";
import { apiRequest } from "../../api/client";
import { useAuth } from "./AuthContext";
import { AuthLayout } from "./AuthLayout";

export function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [demoLoading, setDemoLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = await apiRequest("auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      login(payload);
      navigate("/");
    } catch (err) {
      setError(err.message || strings.auth.genericError);
    } finally {
      setLoading(false);
    }
  };

  const handleDemoLogin = async () => {
    setError("");
    setDemoLoading(true);
    try {
      const payload = await apiRequest("auth/demo-login", {
        method: "POST",
      });
      login(payload);
      navigate("/");
    } catch (err) {
      setError(err.message || strings.auth.genericError);
    } finally {
      setDemoLoading(false);
    }
  };

  return (
    <AuthLayout
      title={strings.auth.welcomeTitle}
      subtitle={strings.auth.welcomeSubtitle}
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <FormField
          id="login-email"
          label={strings.auth.emailLabel}
          type="email"
          autoComplete="email"
          placeholder={strings.auth.emailPlaceholder}
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <FormField
          id="login-password"
          label={strings.auth.passwordLabel}
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        {error ? (
          <p role="alert" className="text-sm text-danger font-medium">
            {error}
          </p>
        ) : null}

        <div className="flex justify-end">
          <Link
            to="/forgot-password"
            className="text-sm text-accent hover:underline min-h-[44px] inline-flex items-center"
          >
            {strings.auth.forgotLink}
          </Link>
        </div>

        <Button type="submit" loading={loading} disabled={demoLoading} className="w-full">
          {strings.auth.signInBtn}
        </Button>
      </form>

      <div className="flex flex-col gap-2 pt-3 border-t border-border">
        <Button
          variant="secondary"
          onClick={handleDemoLogin}
          loading={demoLoading}
          disabled={loading}
          className="w-full"
        >
          <Sparkles className="w-4 h-4 text-accent" aria-hidden="true" />
          {strings.auth.tryDemoBtn}
        </Button>
        <p className="text-xs text-center text-muted">{strings.auth.demoHint}</p>
      </div>

      <p className="text-sm text-center text-muted pt-2 border-t border-border">
        {strings.auth.noAccountPrompt}{" "}
        <Link to="/register" className="text-accent font-medium hover:underline">
          {strings.auth.createAccountLink}
        </Link>
      </p>
    </AuthLayout>
  );
}
