import type { Metadata } from "next";

import { NewImage } from "@/components/ImageEditor";

export const metadata: Metadata = { title: "Dodaj zdjęcie – ScienceNet" };

export default function NewImagePage() {
  return (
    <>
      <h1>Dodaj zdjęcie</h1>
      <NewImage />
    </>
  );
}
