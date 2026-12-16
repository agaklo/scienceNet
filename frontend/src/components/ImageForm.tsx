"use client";

import { useState } from "react";

import type { ImageInput, ImageItem } from "@/lib/api";

interface Props {
  initial?: ImageItem;
  submitLabel: string;
  onSubmit: (data: ImageInput) => Promise<void>;
  onCancel: () => void;
}

const URL_PATTERN = "https?://\\S+";

/** Formularz dodawania i edycji zdjęcia (ładowany leniwie przez next/dynamic). */
export default function ImageForm({ initial, submitLabel, onSubmit, onCancel }: Props) {
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const text = (name: string) => {
      const value = String(form.get(name) ?? "").trim();
      return value || null;
    };
    const date = text("date_created");

    setSaving(true);
    setError(null);
    try {
      await onSubmit({
        title: text("title") ?? "",
        description: text("description"),
        date_created: date ? `${date}T00:00:00Z` : null,
        center: text("center"),
        keywords: (text("keywords") ?? "")
          .split(",")
          .map((k) => k.trim())
          .filter(Boolean),
        thumb_url: text("thumb_url"),
        image_url: text("image_url"),
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Nie udało się zapisać");
      setSaving(false);
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label>
        Tytuł *
        <input name="title" required maxLength={500} defaultValue={initial?.title} />
      </label>
      <label>
        Opis
        <textarea name="description" rows={5} maxLength={10000} defaultValue={initial?.description ?? ""} />
      </label>
      <div className="form-row">
        <label>
          Data wykonania
          <input name="date_created" type="date" defaultValue={initial?.date_created?.slice(0, 10) ?? ""} />
        </label>
        <label>
          Centrum NASA
          <input name="center" maxLength={100} defaultValue={initial?.center ?? ""} placeholder="np. JPL" />
        </label>
      </div>
      <label>
        Słowa kluczowe (oddzielone przecinkami)
        <input name="keywords" defaultValue={initial?.keywords.join(", ")} placeholder="mars, łazik" />
      </label>
      <p className="hint">
        Adres obrazka: otwórz obrazek w przeglądarce, kliknij go prawym przyciskiem i wybierz{" "}
        <strong>Kopiuj adres obrazu</strong>. Adres strony z wynikami (np. google.com/imgres…) nie zadziała.
      </p>
      <label>
        Adres miniatury
        <input name="thumb_url" type="url" pattern={URL_PATTERN} maxLength={1000} defaultValue={initial?.thumb_url ?? ""} placeholder="https://…" />
      </label>
      <label>
        Adres dużego zdjęcia
        <input name="image_url" type="url" pattern={URL_PATTERN} maxLength={1000} defaultValue={initial?.image_url ?? ""} placeholder="https://…" />
      </label>

      {error && <p className="error">{error}</p>}
      <div className="actions">
        <button type="submit" disabled={saving}>
          {saving ? "Zapisywanie…" : submitLabel}
        </button>
        <button type="button" className="secondary" onClick={onCancel} disabled={saving}>
          Anuluj
        </button>
      </div>
    </form>
  );
}
