"use client";

import { useEffect, useState } from "react";

import { translateImage, type ImageItem } from "@/lib/api";

export type TranslationState =
  | { status: "none" }
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "done"; title: string; description: string | null };

/**
 * Tłumaczenie tytułu i opisu zdjęcia z NASA na polski.
 * Jeśli backend ma już tłumaczenie w bazie – używa go od razu,
 * w przeciwnym razie prosi backend o przetłumaczenie modelem.
 */
export function useTranslation(image: ImageItem | null): TranslationState {
  const [result, setResult] = useState<ImageItem | null>(null);
  const [failure, setFailure] = useState<{ key: string; message: string } | null>(null);

  const id = image?.id;
  // po edycji tytułu lub opisu potrzebne jest nowe tłumaczenie – klucz to zdjęcie + jego tekst
  const key = image ? JSON.stringify([image.id, image.title, image.description]) : "";
  // zdjęcia dodane ręcznie są zwykle już po polsku – tłumaczymy tylko te z NASA
  const needed = image?.source === "nasa" && image.title_pl === null;

  useEffect(() => {
    if (id === undefined || !needed) return;
    const controller = new AbortController();
    translateImage(id, controller.signal)
      .then(setResult)
      .catch((err: Error) => {
        if (err.name !== "AbortError") setFailure({ key, message: err.message });
      });
    return () => controller.abort();
  }, [id, key, needed]);

  if (!image) return { status: "none" };
  const fresh = result && JSON.stringify([result.id, result.title, result.description]) === key;
  const translated = image.title_pl !== null ? image : fresh ? result : null;
  if (translated?.title_pl) {
    return { status: "done", title: translated.title_pl, description: translated.description_pl };
  }
  if (!needed) return { status: "none" };
  if (failure?.key === key) return { status: "error", message: failure.message };
  return { status: "loading" };
}
