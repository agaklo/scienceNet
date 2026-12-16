"use client";

import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import ImageCard from "@/components/ImageCard";
import { useVisitKey } from "@/components/useVisitKey";
import { type ImageItem, type SearchMeta, searchStream } from "@/lib/api";

export default function SearchView() {
  // Fraza siedzi w adresie (?q=...) – działa „Wstecz” i można wysłać link do wyników.
  const query = useSearchParams().get("q")?.trim() ?? "";
  const visit = useVisitKey();

  return (
    <>
      {/* key: po „Wstecz” / „Dalej” pole pokazuje frazę z adresu */}
      <SearchForm key={query} query={query} />
      {/* key: nowa fraza albo powrót na stronę = wyniki od nowa (z bazy, więc szybko) */}
      {query && <SearchResults key={`${query}-${visit}`} query={query} />}
    </>
  );
}

function SearchForm({ query }: { query: string }) {
  const [input, setInput] = useState(query);

  function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    const phrase = input.trim();
    if (!phrase || phrase === query) return;
    // zmiana adresu bez przeładowania strony (shallow routing)
    window.history.pushState(null, "", `?q=${encodeURIComponent(phrase)}`);
  }

  return (
    <form className="search" onSubmit={handleSubmit} role="search">
      <input
        type="search"
        value={input}
        onChange={(event) => setInput(event.target.value)}
        placeholder="Szukaj zdjęć NASA, np. Supernova"
        aria-label="Szukana fraza"
        maxLength={200}
      />
      <button type="submit" disabled={!input.trim()}>
        Szukaj
      </button>
    </form>
  );
}

function SearchResults({ query }: { query: string }) {
  const [meta, setMeta] = useState<SearchMeta | null>(null);
  const [images, setImages] = useState<ImageItem[]>([]);
  const [status, setStatus] = useState<"streaming" | "done" | "error">("streaming");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    searchStream(
      query,
      {
        onMeta: setMeta,
        // każde zdjęcie dorysowywane osobno, gdy tylko przyjdzie ze strumienia
        onImage: (image) => setImages((prev) => [...prev, image]),
      },
      controller.signal,
    )
      .then(() => setStatus("done"))
      .catch((err: Error) => {
        if (err.name === "AbortError") return;
        setError(err.message === "Failed to fetch" ? "Brak połączenia z backendem" : err.message);
        setStatus("error");
      });
    return () => controller.abort(); // opuszczenie widoku / nowa fraza przerywa strumień
  }, [query]);

  return (
    <>
      {meta && (
        <p className="search-info">
          „{meta.query}”: {images.length} / {meta.count} zdjęć{" "}
          <span className={`badge badge-from-${meta.source}`}>
            {meta.source === "database" ? "z bazy danych" : "z API NASA"}
          </span>
        </p>
      )}
      {status === "streaming" && !meta && <p className="muted">Szukam…</p>}
      {status === "error" && <p className="error">{error}</p>}
      {status === "done" && images.length === 0 && (
        <p className="muted">Brak wyników dla tej frazy.</p>
      )}
      <div className="grid">
        {images.map((image) => (
          <ImageCard key={image.id} image={image} />
        ))}
      </div>
    </>
  );
}
