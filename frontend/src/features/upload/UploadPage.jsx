import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, Camera, CheckCircle2, KeyRound, Upload } from "lucide-react";
import {
  Button,
  Card,
  Chip,
  ConfidenceMeter,
  FormField,
  Toast,
} from "../../components";
import { apiRequest } from "../../api/client";
import { strings } from "../../content/strings";

const CATEGORIES = [
  "T-shirt", "shirt", "kurta", "sweater", "hoodie", "jacket",
  "jeans", "trousers", "shorts", "skirt", "dress", "ethnic wear",
  "shoes", "accessories",
];

const OCCASIONS = ["Casual", "College", "Office", "Party", "Formal", "Sports"];
const SEASONS = ["summer", "winter", "monsoon", "spring", "autumn", "all-season"];

export function UploadPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [queue, setQueue] = useState([]); // [{ file, name, status, progress, result, error }]
  const [uploading, setUploading] = useState(false);
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [editItem, setEditItem] = useState(null);
  const [saving, setSaving] = useState(false);
  const [toast, setToast] = useState(null);

  const aiQuery = useQuery({
    queryKey: ["ai-settings"],
    queryFn: () => apiRequest("ai-settings"),
  });

  const missingKey = aiQuery.data && !aiQuery.data.has_key;

  const handleFilesSelected = async (e) => {
    const files = Array.from(e.target.files || []).slice(0, 10);
    if (!files.length) return;

    const initialQueue = files.map((file) => ({
      file,
      name: file.name,
      status: "queued",
      result: null,
      error: null,
    }));
    setQueue(initialQueue);
    setSelectedIdx(0);
    setEditItem(null);
    setUploading(true);

    const updated = [...initialQueue];
    for (let i = 0; i < updated.length; i++) {
      updated[i] = { ...updated[i], status: "uploading" };
      setQueue([...updated]);

      const formData = new FormData();
      formData.append("image", updated[i].file);

      try {
        const res = await apiRequest("clothes", {
          method: "POST",
          body: formData,
        });
        updated[i] = { ...updated[i], status: "done", result: res };
        if (i === 0) setEditItem(res);
      } catch (err) {
        updated[i] = { ...updated[i], status: "error", error: err.message };
      }
      setQueue([...updated]);
    }

    setUploading(false);
    queryClient.invalidateQueries({ queryKey: ["clothes"] });
  };

  const handleSelectQueueItem = (idx) => {
    setSelectedIdx(idx);
    if (queue[idx]?.result) {
      setEditItem(queue[idx].result);
    } else {
      setEditItem(null);
    }
  };

  const toggleArrayField = (field, val) => {
    setEditItem((prev) => {
      const curr = prev[field] || [];
      const next = curr.includes(val) ? curr.filter((x) => x !== val) : [...curr, val];
      return { ...prev, [field]: next };
    });
  };

  const handleConfirmSave = async (e) => {
    e.preventDefault();
    if (!editItem) return;
    setSaving(true);
    try {
      const saved = await apiRequest(`clothes/${editItem.clothing_id}`, {
        method: "PUT",
        body: JSON.stringify({
          name: editItem.name,
          category: editItem.category,
          color: editItem.color,
          color_hex: editItem.color_hex,
          season: editItem.season,
          occasions: editItem.occasions,
          notes: editItem.notes || "",
          needs_review: false,
        }),
      });
      setEditItem(saved);
      queryClient.invalidateQueries({ queryKey: ["clothes"] });
      setToast({ tone: "success", message: "Item saved to your wardrobe." });
      if (queue.length <= 1) {
        setTimeout(() => navigate("/wardrobe"), 600);
      }
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-3xl font-medium text-ink">Add Clothing</h1>
        <p className="text-sm text-muted mt-1">
          Upload up to 10 photos (JPG, PNG, WEBP up to 5 MB). Each photo is described once.
        </p>
      </header>

      {missingKey ? (
        <Card className="border-warning/50 bg-surface-subtle flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <KeyRound className="w-5 h-5 text-warning shrink-0 mt-0.5" aria-hidden="true" />
            <div>
              <h2 className="text-base font-medium text-ink">
                {strings.dashboard.missingKeyBannerTitle}
              </h2>
              <p className="text-sm text-muted mt-0.5">
                {strings.dashboard.missingKeyBannerBody}
              </p>
            </div>
          </div>
          <Link to="/profile?tab=ai" className="shrink-0">
            <Button variant="secondary">{strings.dashboard.missingKeyBannerCta}</Button>
          </Link>
        </Card>
      ) : null}

      <Card className="flex flex-col items-center justify-center gap-4 py-8 border-dashed">
        <div className="w-12 h-12 rounded-pill bg-surface-subtle flex items-center justify-center text-accent">
          <Camera className="w-6 h-6" aria-hidden="true" />
        </div>
        <div className="text-center">
          <p className="text-sm font-medium text-ink">
            Choose from camera or gallery
          </p>
          <p className="text-xs text-muted mt-1">
            Select 1 photo for quick review or up to 10 for bulk upload
          </p>
        </div>
        <label className="inline-flex items-center justify-center gap-2 min-h-[44px] px-5 py-2.5 rounded-control bg-accent text-accent-contrast text-sm font-medium cursor-pointer hover:opacity-90">
          <Upload className="w-4 h-4" aria-hidden="true" />
          <span>{uploading ? "Uploading…" : "Select photo(s)"}</span>
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            multiple
            disabled={uploading}
            onChange={handleFilesSelected}
            className="sr-only"
          />
        </label>
      </Card>

      {queue.length > 0 ? (
        <Card className="flex flex-col gap-3">
          <h2 className="text-base font-medium text-ink">Upload queue ({queue.length})</h2>
          <div className="flex flex-col gap-2">
            {queue.map((qItem, idx) => (
              <button
                key={`${qItem.name}-${idx}`}
                type="button"
                onClick={() => handleSelectQueueItem(idx)}
                className={`min-h-[44px] flex items-center justify-between gap-3 px-3 py-2 rounded-control border text-left text-sm ${
                  selectedIdx === idx
                    ? "border-accent bg-surface-subtle"
                    : "border-border bg-surface"
                }`}
              >
                <span className="truncate font-medium text-ink">{qItem.name}</span>
                <span className="text-xs shrink-0 flex items-center gap-1.5">
                  {qItem.status === "uploading" ? "Analysing…" : null}
                  {qItem.status === "queued" ? "Queued" : null}
                  {qItem.status === "done" ? (
                    <span className="text-success flex items-center gap-1">
                      <CheckCircle2 className="w-4 h-4" aria-hidden="true" />
                      Ready
                    </span>
                  ) : null}
                  {qItem.status === "error" ? (
                    <span className="text-danger">{qItem.error}</span>
                  ) : null}
                </span>
              </button>
            ))}
          </div>
        </Card>
      ) : null}

      {editItem ? (
        <Card className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="flex flex-col gap-4">
            <div className="aspect-[3/4] rounded-card overflow-hidden bg-surface-subtle border border-border">
              <img
                src={editItem.image_url}
                alt={editItem.ai_description || editItem.name}
                className="w-full h-full object-cover"
              />
            </div>

            {editItem.duplicate_warning ? (
              <div className="flex items-start gap-2 p-3 rounded-control bg-surface-subtle border border-warning text-xs text-ink">
                <AlertTriangle className="w-4 h-4 text-warning shrink-0 mt-0.5" aria-hidden="true" />
                <span>
                  A similar photo is already in your wardrobe (item #{editItem.duplicate_item_id}).
                </span>
              </div>
            ) : null}

            {editItem.ai_error ? (
              <div className="flex items-start gap-2 p-3 rounded-control bg-surface-subtle border border-warning text-xs text-ink">
                <AlertTriangle className="w-4 h-4 text-warning shrink-0 mt-0.5" aria-hidden="true" />
                <span>
                  Auto-tagging unavailable ({editItem.ai_error.message}). Please tag manually below.
                </span>
              </div>
            ) : (
              <ConfidenceMeter score={editItem.confidence ?? 0} />
            )}
          </div>

          <form onSubmit={handleConfirmSave} className="flex flex-col gap-4">
            <FormField
              id="upload-name"
              label="Item name"
              value={editItem.name || ""}
              onChange={(e) => setEditItem({ ...editItem, name: e.target.value })}
              required
            />

            <FormField id="upload-category" label="Category" required>
              <select
                id="upload-category"
                value={editItem.category}
                onChange={(e) => setEditItem({ ...editItem, category: e.target.value })}
                className="min-h-[44px] w-full px-3.5 py-2.5 rounded-control bg-surface text-ink border border-border text-sm"
              >
                {CATEGORIES.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </FormField>

            <div className="grid grid-cols-2 gap-3">
              <FormField
                id="upload-color"
                label="Primary colour"
                value={editItem.color || ""}
                onChange={(e) => setEditItem({ ...editItem, color: e.target.value })}
                required
              />
              <FormField id="upload-color-hex" label="Colour swatch">
                <input
                  id="upload-color-hex"
                  type="color"
                  value={editItem.color_hex || "#808080"}
                  onChange={(e) => setEditItem({ ...editItem, color_hex: e.target.value })}
                  className="min-h-[44px] w-full p-1 rounded-control bg-surface border border-border cursor-pointer"
                />
              </FormField>
            </div>

            <div className="flex flex-col gap-1.5">
              <span className="text-sm font-medium text-ink">Occasions</span>
              <div className="flex flex-wrap gap-2">
                {OCCASIONS.map((occ) => (
                  <Chip
                    key={occ}
                    selected={(editItem.occasions || []).includes(occ)}
                    onClick={() => toggleArrayField("occasions", occ)}
                  >
                    {occ}
                  </Chip>
                ))}
              </div>
            </div>

            <div className="flex flex-col gap-1.5">
              <span className="text-sm font-medium text-ink">Seasons</span>
              <div className="flex flex-wrap gap-2">
                {SEASONS.map((s) => (
                  <Chip
                    key={s}
                    selected={(editItem.season || []).includes(s)}
                    onClick={() => toggleArrayField("season", s)}
                  >
                    {s}
                  </Chip>
                ))}
              </div>
            </div>

            <FormField
              id="upload-notes"
              label="Notes (optional)"
              value={editItem.notes || ""}
              onChange={(e) => setEditItem({ ...editItem, notes: e.target.value })}
            />

            <div className="flex justify-end gap-3 pt-2">
              <Button type="submit" loading={saving}>
                Confirm &amp; save item
              </Button>
            </div>
          </form>
        </Card>
      ) : null}

      <Toast message={toast?.message} tone={toast?.tone} onDismiss={() => setToast(null)} />
    </div>
  );
}
