"use client";

import { useState } from "react";

interface Props {
  /** Adresy w kolejności prób: gdy pierwszy się nie wczyta, próbujemy następnego. */
  sources: (string | null | undefined)[];
  alt: string;
  className?: string;
}

/**
 * Obrazek ładowany leniwie: przeglądarka pobiera go dopiero, gdy zbliża się do ekranu
 * (loading="lazy"), i dekoduje asynchronicznie. Każdy obrazek ładuje się osobno
 * i płynnie się pojawia, gdy dotrze.
 *
 * Zwykły <img> zamiast next/image, bo adresy obrazków mogą prowadzić do dowolnych
 * serwerów (zdjęcia dodane przez użytkownika), a next/image wymaga listy dozwolonych domen.
 */
export default function LazyImage({ sources, alt, className = "" }: Props) {
  const urls = [...new Set(sources.filter((url): url is string => Boolean(url)))];
  const [attempt, setAttempt] = useState(0);
  const [loaded, setLoaded] = useState(false);
  const src = urls[attempt];

  if (!src) {
    return <div className={`lazy-image lazy-image-empty ${className}`}>Brak obrazka</div>;
  }

  return (
    <div className={`lazy-image ${className}`} data-status={loaded ? "loaded" : "loading"}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        key={src}
        src={src}
        alt={alt}
        loading="lazy"
        decoding="async"
        onLoad={() => setLoaded(true)}
        onError={() => setAttempt((a) => a + 1)}
      />
    </div>
  );
}
