import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { PlusCircle, RefreshCw, Search, Shirt, Trash2 } from "lucide-react";
import {
  Button,
  Chip,
  Drawer,
  EmptyState,
  FormField,
  ItemTile,
  Skeleton,
  Toast,
} from "../../components";
import { GlassSelect } from "@/components/liquid-glass/glass-select";
import { apiRequest } from "../../api/client";
import { strings } from "../../content/strings";

const CATEGORIES = [
  "T-shirt", "shirt", "kurta", "sweater", "hoodie", "jacket",
  "jeans", "trousers", "shorts", "skirt", "dress", "ethnic wear",
  "shoes", "accessories",
];

const OCCASIONS = ["Casual", "College", "Office", "Party", "Formal", "Sports"];

export function WardrobePage() {
  const queryClient = useQueryClient();
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [occasion, setOccasion] = useState("");
  const [season, setSeason] = useState("");
  const [selected, setSelected] = useState(null);
  const [saving, setSaving] = useState(false);
  const [redescribing, setRedescribing] = useState(false);
  const [toast, setToast] = useState(null);

  const queryString = new URLSearchParams(
    Object.fromEntries(
      Object.entries({ q, category, occasion, season }).filter(([, v]) => Boolean(v))
    )
  ).toString();

  const clothesQuery = useQuery({
    queryKey: ["clothes", queryString],
    queryFn: () => apiRequest(`clothes${queryString ? `?${queryString}` : ""}`),
  });

  const handleSaveEdit = async (e) => {
    e.preventDefault();
    if (!selected) return;
    setSaving(true);
    try {
      const updated = await apiRequest(`clothes/${selected.clothing_id}`, {
        method: "PUT",
        body: JSON.stringify({
          name: selected.name,
          category: selected.category,
          color: selected.color,
          color_hex: selected.color_hex,
          notes: selected.notes || "",
          occasions: selected.occasions || [],
          season: selected.season || [],
        }),
      });
      setSelected(updated);
      queryClient.invalidateQueries({ queryKey: ["clothes"] });
      setToast({ tone: "success", message: strings.wardrobe.itemUpdated });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!selected) return;
    try {
      await apiRequest(`clothes/${selected.clothing_id}`, { method: "DELETE" });
      setSelected(null);
      queryClient.invalidateQueries({ queryKey: ["clothes"] });
      setToast({ tone: "info", message: strings.wardrobe.itemRemoved });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    }
  };

  const handleRedescribe = async () => {
    if (!selected) return;
    setRedescribing(true);
    try {
      const updated = await apiRequest(`clothes/${selected.clothing_id}/redescribe`, {
        method: "POST",
      });
      setSelected(updated);
      queryClient.invalidateQueries({ queryKey: ["clothes"] });
      setToast({ tone: "success", message: strings.wardrobe.itemRedescribed });
    } catch (err) {
      setToast({ tone: "danger", message: err.message });
    } finally {
      setRedescribing(false);
    }
  };

  const items = clothesQuery.data || [];

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-medium text-ink">{strings.wardrobe.title}</h1>
          <p className="text-sm text-muted mt-1">
            {items.length} item{items.length === 1 ? "" : "s"}
          </p>
        </div>
        <Link to="/upload">
          <Button variant="primary">
            <PlusCircle className="w-4 h-4" aria-hidden="true" />
            {strings.wardrobe.addItemCta}
          </Button>
        </Link>
      </header>

      <div className="flex flex-col gap-3">
        <div className="relative max-w-md">
          <Search
            className="w-4 h-4 text-muted absolute left-3.5 top-1/2 -translate-y-1/2"
            aria-hidden="true"
          />
          <input
            type="search"
            aria-label="Search wardrobe"
            placeholder={strings.wardrobe.searchPlaceholder}
            value={q}
            onChange={(e) => setQ(e.target.value)}
            className="min-h-[44px] w-full pl-10 pr-4 py-2 rounded-control bg-surface text-ink border border-border text-sm"
          />
        </div>

        <div className="flex flex-wrap gap-2">
          <Chip selected={!category} onClick={() => setCategory("")}>
            {strings.wardrobe.allCategories}
          </Chip>
          {CATEGORIES.slice(0, 8).map((cat) => (
            <Chip
              key={cat}
              selected={category === cat}
              onClick={() => setCategory(category === cat ? "" : cat)}
            >
              {cat.charAt(0).toUpperCase() + cat.slice(1)}
            </Chip>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Chip selected={!occasion} onClick={() => setOccasion("")}>
            {strings.wardrobe.allOccasions}
          </Chip>
          {OCCASIONS.map((occ) => (
            <Chip
              key={occ}
              selected={occasion === occ}
              onClick={() => setOccasion(occasion === occ ? "" : occ)}
            >
              {occ}
            </Chip>
          ))}
          <GlassSelect
            label={<span className="sr-only">Filter by season</span>}
            value={season || "all"}
            onValueChange={(next) => setSeason(next === "all" || !next ? "" : next)}
            options={[
              { value: "all", label: "All seasons" },
              { value: "summer", label: "Summer" },
              { value: "winter", label: "Winter" },
              { value: "monsoon", label: "Monsoon" },
              { value: "spring", label: "Spring" },
              { value: "autumn", label: "Autumn" },
              { value: "all-season", label: "All-season" },
            ]}
            className="!w-44 !gap-0"
          />
        </div>
      </div>

      {clothesQuery.isLoading ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((n) => (
            <Skeleton key={n} className="aspect-[3/4] w-full rounded-card" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          icon={Shirt}
          title={strings.wardrobe.emptyTitle}
          description={strings.wardrobe.emptyDescription}
          action={
            <Link to="/upload">
              <Button variant="primary">{strings.wardrobe.addItemCta}</Button>
            </Link>
          }
        />
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          {items.map((item) => (
            <ItemTile key={item.clothing_id} item={item} onClick={() => setSelected(item)} />
          ))}
        </div>
      )}

      <Drawer
        open={Boolean(selected)}
        onClose={() => setSelected(null)}
        title={selected?.name || "Item details"}
      >
        {selected ? (
          <form onSubmit={handleSaveEdit} className="flex flex-col gap-4">
            <div className="aspect-[3/4] rounded-card overflow-hidden bg-surface-subtle border border-border">
              <img
                src={selected.image_url}
                alt={selected.ai_description || selected.name}
                className="w-full h-full object-cover"
              />
            </div>

            {selected.ai_description ? (
              <p className="text-xs text-muted">{selected.ai_description}</p>
            ) : null}

            <FormField
              id="drawer-name"
              label="Name"
              value={selected.name || ""}
              onChange={(e) => setSelected({ ...selected, name: e.target.value })}
            />

            <GlassSelect
              label="Category"
              value={selected.category}
              onValueChange={(next) => {
                if (next) setSelected({ ...selected, category: next });
              }}
              options={CATEGORIES.map((cat) => ({
                value: cat,
                label: cat.charAt(0).toUpperCase() + cat.slice(1),
              }))}
              className="!w-full"
            />

            <FormField
              id="drawer-color"
              label="Colour"
              value={selected.color || ""}
              onChange={(e) => setSelected({ ...selected, color: e.target.value })}
            />

            <FormField
              id="drawer-notes"
              label="Notes"
              value={selected.notes || ""}
              onChange={(e) => setSelected({ ...selected, notes: e.target.value })}
            />

            <div className="flex flex-wrap gap-2 pt-2">
              <Button type="submit" loading={saving} className="flex-1">
                Save changes
              </Button>
              <Button
                variant="secondary"
                onClick={handleRedescribe}
                loading={redescribing}
                title="Re-run AI description"
              >
                <RefreshCw className="w-4 h-4" aria-hidden="true" />
              </Button>
              <Button variant="danger" onClick={handleDelete} title="Delete item">
                <Trash2 className="w-4 h-4" aria-hidden="true" />
              </Button>
            </div>
          </form>
        ) : null}
      </Drawer>

      <Toast message={toast?.message} tone={toast?.tone} onDismiss={() => setToast(null)} />
    </div>
  );
}
