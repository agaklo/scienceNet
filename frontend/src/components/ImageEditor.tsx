"use client";

import dynamic from "next/dynamic";
import { useParams, useRouter } from "next/navigation";

import { useImage } from "@/components/useImage";
import { useVisitKey } from "@/components/useVisitKey";
import { createImage, type ImageInput, updateImage } from "@/lib/api";

// Formularz ładowany leniwie – jego kod nie obciąża wyszukiwarki ani kolekcji.
const ImageForm = dynamic(() => import("@/components/ImageForm"), {
  loading: () => <p className="muted">Ładowanie formularza…</p>,
});

/** Dodawanie nowego zdjęcia. */
export function NewImage() {
  const router = useRouter();
  const visit = useVisitKey(); // po powrocie na stronę formularz jest pusty

  async function handleSubmit(data: ImageInput) {
    const created = await createImage(data);
    router.push(`/zdjecie/${created.id}`);
  }

  return <ImageForm key={visit} submitLabel="Dodaj zdjęcie" onSubmit={handleSubmit} onCancel={() => router.back()} />;
}

/** Edycja istniejącego zdjęcia. */
export function EditImage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { image, error } = useImage(id);

  if (error) return <p className="error">{error}</p>;
  if (!image) return <p className="muted">Ładowanie…</p>;

  async function handleSubmit(data: ImageInput) {
    await updateImage(Number(id), data);
    router.push(`/zdjecie/${id}`);
  }

  return (
    // key: formularz wypełniany zawsze aktualnymi danymi z bazy
    <ImageForm key={image.updated_at} initial={image} submitLabel="Zapisz zmiany" onSubmit={handleSubmit} onCancel={() => router.back()} />
  );
}
