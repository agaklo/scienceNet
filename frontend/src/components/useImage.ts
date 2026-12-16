"use client";

import { useEffect, useState } from "react";

import { ApiError, getImage, type ImageItem } from "@/lib/api";

/** Pobiera jedno zdjęcie z backendu. */
export function useImage(id: string) {
  const [image, setImage] = useState<ImageItem | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    getImage(id, controller.signal)
      .then((data) => {
        setImage(data);
        setError(null);
      })
      .catch((err: Error) => {
        if (err.name === "AbortError") return;
        setError(err instanceof ApiError && err.status === 404 ? "Nie ma takiego zdjęcia." : err.message);
      });
    return () => controller.abort();
  }, [id]);

  return { image, error };
}
