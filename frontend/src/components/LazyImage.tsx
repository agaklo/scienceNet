"use client";

import { useState } from "react";

interface Props {
  src: string | null;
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
export default function LazyImage({ src, alt, className = "" }: Props) {
  const [status, setStatus] = useState<"loading" | "loaded" | "error">("loading");

  if (!src || status === "error") {
    return <div className={`lazy-image lazy-image-empty ${className}`}>Brak obrazka</div>;
  }

  return (
    <div className={`lazy-image ${className}`} data-status={status}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={src}
        alt={alt}
        loading="lazy"
        decoding="async"
        onLoad={() => setStatus("loaded")}
        onError={() => setStatus("error")}
      />
    </div>
  );
}
