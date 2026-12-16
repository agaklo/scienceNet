"use client";

import { useEffect } from "react";

/** Podgląd zdjęcia na cały ekran (ładowany leniwie – dopiero po kliknięciu). */
export default function Lightbox({ src, alt, onClose }: { src: string; alt: string; onClose: () => void }) {
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => event.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <div className="lightbox" role="dialog" aria-modal="true" aria-label={alt} onClick={onClose}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={src} alt={alt} />
      <button type="button" className="lightbox-close" onClick={onClose} aria-label="Zamknij">
        ×
      </button>
    </div>
  );
}
