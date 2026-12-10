import React, { useState } from "react";
import { Link } from "react-router-dom";
import { Button, FormField } from "../../components";
import { strings } from "../../content/strings";
import { apiRequest } from "../../api/client";
import { AuthLayout } from "./AuthLayout";

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await apiRequest("auth/password-reset", {
        method: "POST",
        body: JSON.stringify({ email }),
      });
      setSent(true);
    } catch (err) {
      setError(err.message || strings.auth.genericError);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout
      title={strings.auth.forgotTitle}
      subtitle={strings.auth.forgotSubtitle}
    >
      {sent ? (
        <div className="flex flex-col gap-4">
          <p className="text-sm text-success font-medium">
            {strings.auth.resetSentMessage}
          </p>
          <Link to="/login" className="text-sm text-accent font-medium hover:underline">
            {strings.auth.backToSignIn}
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <FormField
            id="forgot-email"
            label={strings.auth.emailLabel}
            type="email"
            placeholder={strings.auth.emailPlaceholder}
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          {error ? (
            <p role="alert" className="text-sm text-danger font-medium">
              {error}
            </p>
          ) : null}
          <Button type="submit" loading={loading} className="w-full">
            {strings.auth.sendResetBtn}
          </Button>
          <Link to="/login" className="text-sm text-center text-muted hover:text-ink">
            {strings.auth.backToSignIn}
          </Link>
        </form>
      )}
    </AuthLayout>
  );
}
