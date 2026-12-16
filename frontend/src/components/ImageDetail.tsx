"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";

import LazyImage from "@/components/LazyImage";
import { useImage } from "@/components/useImage";
import { useTranslation } from "@/components/useTranslation";
import { deleteImage, TRANSLATION_MODEL } from "@/lib/api";

// Kod podglądu pobierany dopiero, gdy użytkownik kliknie zdjęcie.
const Lightbox = dynamic(() => import("@/components/Lightbox"));

export default function ImageDetail() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { image, error } = useImage(id);
  const translation = useTranslation(image);
  const [showOriginal, setShowOriginal] = useState(false);
  const [preview, setPreview] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  if (error) return <p className="error">{error}</p>;
  if (!image) return <p className="muted">Ładowanie…</p>;

  const big = image.image_url ?? image.thumb_url;
  const polish = translation.status === "done" && !showOriginal;
  const title = polish ? translation.title : image.title;
  const description = polish ? translation.description : image.description;

  async function handleDelete() {
    if (!image || !window.confirm(`Usunąć zdjęcie „${image.title}”?`)) return;
    setDeleting(true);
    try {
      await deleteImage(image.id);
      router.push("/kolekcja");
    } catch (err) {
      setDeleteError(err instanceof Error ? err.message : "Nie udało się usunąć");
      setDeleting(false);
    }
  }

  return (
    <article className="detail">
      <button type="button" className="link-button" onClick={() => router.back()}>
        ← Wróć
      </button>
      <h1 lang={polish ? "pl" : undefined}>{title}</h1>
      {translation.status !== "none" && (
        <div className="translation" aria-live="polite">
          {translation.status === "loading" && (
            <p className="muted">Tłumaczę tytuł i opis modelem {TRANSLATION_MODEL}…</p>
          )}
          {translation.status === "error" && <p className="error">{translation.message}</p>}
          {translation.status === "done" && (
            <>
              <div className="filters" role="group" aria-label="Język opisu">
                <button
                  type="button"
                  className={showOriginal ? "filter" : "filter active"}
                  onClick={() => setShowOriginal(false)}
                >
                  PL
                </button>
                <button
                  type="button"
                  className={showOriginal ? "filter active" : "filter"}
                  onClick={() => setShowOriginal(true)}
                >
                  Oryginał (EN)
                </button>
              </div>
              <span className="muted">Tłumaczenie maszynowe – {TRANSLATION_MODEL}</span>
            </>
          )}
        </div>
      )}

      <button
        type="button"
        className="detail-image"
        onClick={() => big && setPreview(true)}
        aria-label="Powiększ zdjęcie"
        disabled={!big}
      >
        <LazyImage sources={[image.image_url, image.thumb_url]} alt={title} />
      </button>

      <dl className="meta">
        <dt>Źródło</dt>
        <dd>
          <span className={`badge badge-${image.source}`}>{image.source === "nasa" ? "NASA" : "Moje"}</span>
          {image.nasa_id && <> {image.nasa_id}</>}
        </dd>
        {image.date_created && (
          <>
            <dt>Data wykonania</dt>
            <dd>{new Date(image.date_created).toLocaleDateString("pl-PL")}</dd>
          </>
        )}
        {image.center && (
          <>
            <dt>Centrum</dt>
            <dd>{image.center}</dd>
          </>
        )}
        {image.keywords.length > 0 && (
          <>
            <dt>Słowa kluczowe</dt>
            <dd>{image.keywords.join(", ")}</dd>
          </>
        )}
      </dl>
      {description && (
        <p className="description" lang={polish ? "pl" : undefined}>
          {description}
        </p>
      )}

      {deleteError && <p className="error">{deleteError}</p>}
      <div className="actions">
        <Link href={`/zdjecie/${image.id}/edytuj`} className="button">
          Edytuj
        </Link>
        <button type="button" className="danger" onClick={handleDelete} disabled={deleting}>
          {deleting ? "Usuwanie…" : "Usuń"}
        </button>
      </div>

      {preview && big && <Lightbox src={big} alt={image.title} onClose={() => setPreview(false)} />}
    </article>
  );
}
