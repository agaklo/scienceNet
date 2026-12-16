"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import ImageCard from "@/components/ImageCard";
import { useVisitKey } from "@/components/useVisitKey";
import { type ImageItem, type ImageSource, listImages } from "@/lib/api";

const PAGE_SIZE = 24;

const FILTERS: { value: ImageSource | undefined; label: string }[] = [
  { value: undefined, label: "Wszystkie" },
  { value: "nasa", label: "Z NASA" },
  { value: "user", label: "Moje" },
];

export default function CollectionView() {
  const [source, setSource] = useState<ImageSource | undefined>(undefined);
  const visit = useVisitKey();

  return (
    <>
      <div className="filters" role="group" aria-label="Filtr źródła">
        {FILTERS.map((filter) => (
          <button
            key={filter.label}
            type="button"
            className={source === filter.value ? "filter active" : "filter"}
            onClick={() => setSource(filter.value)}
          >
            {filter.label}
          </button>
        ))}
      </div>
      {/* key: zmiana filtra albo powrót na stronę = lista pobrana od nowa */}
      <InfiniteList key={`${source ?? "all"}-${visit}`} source={source} />
    </>
  );
}

/** Lista doładowująca kolejne strony, gdy użytkownik przewinie do jej końca. */
function InfiniteList({ source }: { source?: ImageSource }) {
  const [images, setImages] = useState<ImageItem[]>([]);
  const [total, setTotal] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const sentinel = useRef<HTMLDivElement>(null);
  const busy = useRef(false);

  const hasMore = total === null || images.length < total;

  const loadMore = useCallback(async () => {
    if (busy.current) return;
    busy.current = true;
    setLoading(true);
    try {
      const page = await listImages(images.length, PAGE_SIZE, source);
      setImages((prev) => {
        // gdy w międzyczasie przybyło zdjęć, strony się przesuwają – pomijamy powtórki
        const known = new Set(prev.map((image) => image.id));
        return [...prev, ...page.items.filter((image) => !known.has(image.id))];
      });
      setTotal(page.total);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Nie udało się pobrać zdjęć");
    } finally {
      busy.current = false;
      setLoading(false);
    }
  }, [images.length, source]);

  // IntersectionObserver: gdy znacznik pod listą pojawi się na ekranie – pobierz następną stronę
  useEffect(() => {
    const element = sentinel.current;
    if (!element || !hasMore || error) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting) void loadMore();
      },
      { rootMargin: "400px" }, // zaczynamy wcześniej, zanim użytkownik dojdzie do końca
    );
    observer.observe(element);
    return () => observer.disconnect();
  }, [hasMore, error, loadMore]);

  return (
    <>
      {total !== null && (
        <p className="muted">
          Wyświetlono {images.length} z {total}
        </p>
      )}
      <div className="grid">
        {images.map((image) => (
          <ImageCard key={image.id} image={image} />
        ))}
      </div>
      {total === 0 && <p className="muted">Brak zdjęć. Wyszukaj coś albo dodaj własne zdjęcie.</p>}
      {error && (
        <p className="error">
          {error}{" "}
          <button type="button" className="link-button" onClick={() => void loadMore()}>
            Spróbuj ponownie
          </button>
        </p>
      )}
      {loading && <p className="muted">Ładowanie…</p>}
      <div ref={sentinel} aria-hidden="true" />
    </>
  );
}
