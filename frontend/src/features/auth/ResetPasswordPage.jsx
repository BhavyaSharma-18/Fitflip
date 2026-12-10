import React, { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Button, FormField } from "../../components";
import { strings } from "../../content/strings";
import { apiRequest } from "../../api/client";
import { AuthLayout } from "./AuthLayout";

export function ResetPasswordPage() {
  const [params] = useSearchParams();
  const uid = params.get("uid") || "";
  const token = params.get("token") || "";
  const [newPassword, setNewPassword] = useState("");
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await apiRequest("auth/password-reset/confirm", {
        method: "POST",
        body: JSON.stringify({ uid, token, new_password: newPassword }),
      });
      setDone(true);
    } catch (err) {
      setError(err.message || strings.auth.genericError);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout
      title={strings.auth.resetConfirmTitle}
      subtitle={strings.auth.resetConfirmSubtitle}
    >
      {done ? (
        <div className="flex flex-col gap-4">
          <p className="text-sm text-success font-medium">
            {strings.auth.resetSuccessMessage}
          </p>
          <Link to="/login" className="text-sm text-accent font-medium hover:underline">
            {strings.auth.signInLink}
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <FormField
            id="reset-new-password"
            label={strings.auth.newPasswordLabel}
            type="password"
            placeholder={strings.auth.passwordPlaceholder}
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            required
          />
          {error ? (
            <p role="alert" className="text-sm text-danger font-medium">
              {error}
            </p>
          ) : null}
          <Button type="submit" loading={loading} className="w-full">
            {strings.auth.confirmResetBtn}
          </Button>
        </form>
      )}
    </AuthLayout>
  );
}
