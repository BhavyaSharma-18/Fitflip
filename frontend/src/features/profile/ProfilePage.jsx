import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Eye, EyeOff, Download, Trash2, CheckCircle2, AlertCircle } from "lucide-react";
import {
  Button,
  Card,
  Chip,
  FormField,
  Modal,
  Skeleton,
  Tabs,
  Toast,
} from "../../components";
import { apiRequest } from "../../api/client";
import { strings } from "../../content/strings";
import { useAuth } from "../auth/AuthContext";

const STYLE_OPTIONS = ["minimal", "streetwear", "ethnic", "formal", "sporty", "casual"];

const PROVIDER_DEFAULTS = {
  gemini: "gemini-2.5-flash",
  claude: "claude-3-5-sonnet-latest",
  openai: "gpt-4o-mini",
  fake: "fake-v1",
};

export function ProfilePage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialTab = searchParams.get("tab") || "personal";
  const [activeTab, setActiveTab] = useState(initialTab);
  const { updateUser, logout } = useAuth();
  const queryClient = useQueryClient();
  const [toast, setToast] = useState(null);

  const profileQuery = useQuery({
    queryKey: ["profile"],
    queryFn: () => apiRequest("profile"),
  });

  const aiQuery = useQuery({
    queryKey: ["ai-settings"],
    queryFn: () => apiRequest("ai-settings"),
  });

  // Personal state
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [city, setCity] = useState("");
  const [styles, setStyles] = useState([]);
  const [colorsText, setColorsText] = useState("");
  const [trainingConsent, setTrainingConsent] = useState(false);
  const [savingProfile, setSavingProfile] = useState(false);

  // AI settings state
  const [provider, setProvider] = useState("gemini");
  const [model, setModel] = useState("gemini-2.5-flash");
  const [apiKey, setApiKey] = useState("");
  const [showKey, setShowKey] = useState(false);
  const [savingAi, setSavingAi] = useState(false);
  const [testingAi, setTestingAi] = useState(false);
  const [testResult, setTestResult] = useState(null);

  // Password & delete state
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [savingPwd, setSavingPwd] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [deleteConfirm, setDeleteConfirm] = useState("");
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    if (profileQuery.data) {
      setName(profileQuery.data.name || "");
      setEmail(profileQuery.data.email || "");
      setCity(profileQuery.data.city || "");
      setStyles(profileQuery.data.styles || []);
      setColorsText((profileQuery.data.favorite_colors || []).join(", "));
      setTrainingConsent(Boolean(profileQuery.data.allow_corrections_for_training));
    }
  }, [profileQuery.data]);

  useEffect(() => {
    if (aiQuery.data) {
      setProvider(aiQuery.data.provider || "gemini");
      setModel(aiQuery.data.model || PROVIDER_DEFAULTS.gemini);
    }
  }, [aiQuery.data]);

  const handleTabChange = (id) => {
    setActiveTab(id);
    setSearchParams({ tab: id });
  };

  const toggleStyle = (tag) => {
    setStyles((prev) =>
      prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]
    );
  };

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setSavingProfile(true);
    try {
      const favorite_colors = colorsText
        .split(",")
        .map((c) => c.trim())
        .filter(Boolean);
      const updated = await apiRequest("profile", {
        method: "PUT",
        body: JSON.stringify({
          name,
          email,
          city,
          styles,
          favorite_colors,
          allow_corrections_for_training: trainingConsent,
        }),
      });
      updateUser(updated);
      queryClient.setQueryData(["profile"], updated);
      setToast({ tone: "success", message: strings.profile.profileSaved });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setSavingProfile(false);
    }
  };

  const handleSaveAi = async (e) => {
    e.preventDefault();
    setSavingAi(true);
    setTestResult(null);
    try {
      const payload = { provider, model };
      if (apiKey.trim()) payload.api_key = apiKey.trim();
      const updated = await apiRequest("ai-settings", {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      setApiKey("");
      queryClient.setQueryData(["ai-settings"], updated);
      queryClient.invalidateQueries({ queryKey: ["profile"] });
      setToast({ tone: "success", message: strings.profile.aiSaved });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setSavingAi(false);
    }
  };

  const handleTestAi = async () => {
    setTestingAi(true);
    setTestResult(null);
    try {
      const res = await apiRequest("ai-settings/test", { method: "POST" });
      setTestResult({ ok: true, message: res.detail });
    } catch (err) {
      setTestResult({ ok: false, message: err.message });
    } finally {
      setTestingAi(false);
    }
  };

  const handleRemoveKey = async () => {
    try {
      const updated = await apiRequest("ai-settings/key", { method: "DELETE" });
      queryClient.setQueryData(["ai-settings"], updated);
      queryClient.invalidateQueries({ queryKey: ["profile"] });
      setTestResult(null);
      setToast({ tone: "info", message: strings.profile.keyRemoved });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    setSavingPwd(true);
    try {
      await apiRequest("profile/change-password", {
        method: "POST",
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword,
        }),
      });
      setCurrentPassword("");
      setNewPassword("");
      setToast({ tone: "success", message: strings.profile.passwordChanged });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setSavingPwd(false);
    }
  };

  const handleExport = async () => {
    try {
      const data = await apiRequest("profile/export");
      const blob = new Blob([JSON.stringify(data, null, 2)], {
        type: "application/json",
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "fitflip-export.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    }
  };

  const handleDeleteAccount = async () => {
    setDeleting(true);
    try {
      await apiRequest("profile", {
        method: "DELETE",
        body: JSON.stringify({ confirmation: deleteConfirm }),
      });
      logout();
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
      setDeleting(false);
    }
  };

  if (profileQuery.isLoading || aiQuery.isLoading) {
    return (
      <div className="flex flex-col gap-4">
        <Skeleton className="h-9 w-56" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-3xl font-medium text-ink">{strings.profile.title}</h1>
        <p className="text-sm text-muted mt-1">{strings.profile.subtitle}</p>
      </header>

      <Tabs
        activeId={activeTab}
        onChange={handleTabChange}
        tabs={[
          { id: "personal", label: strings.profile.tabs.personal },
          { id: "ai", label: strings.profile.tabs.ai },
          { id: "privacy", label: strings.profile.tabs.privacy },
        ]}
      />

      {activeTab === "personal" ? (
        <Card>
          <form onSubmit={handleSaveProfile} className="flex flex-col gap-4 max-w-xl">
            <FormField
              id="profile-name"
              label={strings.auth.nameLabel}
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
            <FormField
              id="profile-email"
              label={strings.auth.emailLabel}
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
            <FormField
              id="profile-city"
              label={strings.auth.cityLabel}
              value={city}
              onChange={(e) => setCity(e.target.value)}
            />

            <div className="flex flex-col gap-2">
              <span className="text-sm font-medium text-ink">
                {strings.profile.stylesLabel}
              </span>
              <div className="flex flex-wrap gap-2">
                {STYLE_OPTIONS.map((tag) => (
                  <Chip
                    key={tag}
                    selected={styles.includes(tag)}
                    onClick={() => toggleStyle(tag)}
                  >
                    {tag}
                  </Chip>
                ))}
              </div>
            </div>

            <FormField
              id="profile-colors"
              label={strings.profile.colorsLabel}
              placeholder={strings.profile.colorsPlaceholder}
              value={colorsText}
              onChange={(e) => setColorsText(e.target.value)}
            />

            <div className="pt-2">
              <Button type="submit" loading={savingProfile}>
                {strings.profile.saveProfileBtn}
              </Button>
            </div>
          </form>
        </Card>
      ) : null}

      {activeTab === "ai" ? (
        <Card className="flex flex-col gap-5 max-w-xl">
          <p className="text-sm text-muted bg-surface-subtle p-3.5 rounded-control border border-border">
            {strings.profile.aiPrivacyNote}
          </p>

          <form onSubmit={handleSaveAi} className="flex flex-col gap-4">
            <FormField id="ai-provider" label={strings.profile.providerLabel}>
              <select
                id="ai-provider"
                value={provider}
                onChange={(e) => {
                  const next = e.target.value;
                  setProvider(next);
                  setModel(PROVIDER_DEFAULTS[next] || "");
                }}
                className="min-h-[44px] w-full px-3.5 py-2.5 rounded-control bg-surface text-ink border border-border text-sm"
              >
                <option value="gemini">Google Gemini</option>
                <option value="claude">Anthropic Claude</option>
                <option value="openai">OpenAI</option>
                <option value="fake">Demo / Offline Provider</option>
              </select>
            </FormField>

            <FormField
              id="ai-model"
              label={strings.profile.modelLabel}
              value={model}
              onChange={(e) => setModel(e.target.value)}
            />

            {provider !== "fake" ? (
              <div className="flex flex-col gap-1.5">
                <label htmlFor="ai-api-key" className="text-sm font-medium text-ink">
                  {strings.profile.apiKeyLabel}
                </label>
                <div className="flex gap-2">
                  <input
                    id="ai-api-key"
                    type={showKey ? "text" : "password"}
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    placeholder={strings.profile.apiKeyPlaceholder}
                    className="min-h-[44px] flex-1 px-3.5 py-2.5 rounded-control bg-surface text-ink border border-border text-sm"
                  />
                  <Button
                    variant="secondary"
                    onClick={() => setShowKey((s) => !s)}
                    aria-label={showKey ? strings.profile.hideKey : strings.profile.showKey}
                  >
                    {showKey ? (
                      <EyeOff className="w-4 h-4" aria-hidden="true" />
                    ) : (
                      <Eye className="w-4 h-4" aria-hidden="true" />
                    )}
                  </Button>
                </div>
                {aiQuery.data?.key_last4 ? (
                  <p className="text-xs text-muted">
                    {strings.profile.apiKeySavedHint(aiQuery.data.key_last4)}
                  </p>
                ) : null}
              </div>
            ) : null}

            <div className="flex flex-wrap gap-3 pt-2">
              <Button type="submit" loading={savingAi}>
                {strings.profile.saveAiBtn}
              </Button>
              <Button
                variant="secondary"
                onClick={handleTestAi}
                loading={testingAi}
                disabled={!aiQuery.data?.has_key && provider !== "fake"}
              >
                {strings.profile.testKeyBtn}
              </Button>
              {aiQuery.data?.key_last4 ? (
                <Button variant="ghost" onClick={handleRemoveKey}>
                  {strings.profile.removeKeyBtn}
                </Button>
              ) : null}
            </div>

            {testResult ? (
              <div
                role="status"
                className={`flex items-center gap-2 text-sm font-medium ${
                  testResult.ok ? "text-success" : "text-danger"
                }`}
              >
                {testResult.ok ? (
                  <CheckCircle2 className="w-4 h-4 shrink-0" aria-hidden="true" />
                ) : (
                  <AlertCircle className="w-4 h-4 shrink-0" aria-hidden="true" />
                )}
                <span>{testResult.message}</span>
              </div>
            ) : null}
          </form>
        </Card>
      ) : null}

      {activeTab === "privacy" ? (
        <div className="flex flex-col gap-4 max-w-xl">
          <Card className="flex flex-col gap-4">
            <label className="flex items-start gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={trainingConsent}
                onChange={(e) => setTrainingConsent(e.target.checked)}
                className="mt-1 w-4 h-4 accent-accent"
              />
              <span className="text-sm text-ink">
                {strings.profile.trainingConsentLabel}
              </span>
            </label>
            <div>
              <Button variant="secondary" onClick={handleSaveProfile} loading={savingProfile}>
                {strings.common.save}
              </Button>
            </div>
          </Card>

          <Card>
            <h2 className="text-lg font-medium text-ink mb-3">
              {strings.profile.changePasswordTitle}
            </h2>
            <form onSubmit={handleChangePassword} className="flex flex-col gap-4">
              <FormField
                id="pwd-current"
                label={strings.profile.currentPasswordLabel}
                type="password"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                required
              />
              <FormField
                id="pwd-new"
                label={strings.auth.newPasswordLabel}
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
              />
              <div>
                <Button type="submit" loading={savingPwd}>
                  {strings.profile.changePasswordBtn}
                </Button>
              </div>
            </form>
          </Card>

          <Card className="flex flex-col gap-3">
            <h2 className="text-lg font-medium text-ink">{strings.profile.exportTitle}</h2>
            <p className="text-sm text-muted">{strings.profile.exportDescription}</p>
            <div>
              <Button variant="secondary" onClick={handleExport}>
                <Download className="w-4 h-4" aria-hidden="true" />
                {strings.profile.exportBtn}
              </Button>
            </div>
          </Card>

          <Card className="flex flex-col gap-3 border-danger/40">
            <h2 className="text-lg font-medium text-danger">{strings.profile.deleteTitle}</h2>
            <p className="text-sm text-muted">{strings.profile.deleteDescription}</p>
            <div>
              <Button variant="danger" onClick={() => setDeleteOpen(true)}>
                <Trash2 className="w-4 h-4" aria-hidden="true" />
                {strings.profile.deleteBtn}
              </Button>
            </div>
          </Card>
        </div>
      ) : null}

      <Modal
        open={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        title={strings.profile.deleteModalTitle}
        footer={
          <>
            <Button variant="secondary" onClick={() => setDeleteOpen(false)}>
              {strings.common.cancel}
            </Button>
            <Button variant="danger" onClick={handleDeleteAccount} loading={deleting}>
              {strings.profile.deleteBtn}
            </Button>
          </>
        }
      >
        <div className="flex flex-col gap-4">
          <p>{strings.profile.deleteModalPrompt}</p>
          <FormField
            id="delete-confirm"
            label={strings.profile.deleteConfirmLabel}
            placeholder={strings.profile.deleteConfirmPlaceholder}
            value={deleteConfirm}
            onChange={(e) => setDeleteConfirm(e.target.value)}
          />
        </div>
      </Modal>

      <Toast
        message={toast?.message}
        tone={toast?.tone}
        onDismiss={() => setToast(null)}
      />
    </div>
  );
}
