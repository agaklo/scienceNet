import { Suspense } from "react";

import { EditImage } from "@/components/ImageEditor";

export default function EditImagePage() {
  return (
    <>
      <h1>Edycja zdjęcia</h1>
      <Suspense fallback={<p className="muted">Ładowanie…</p>}>
        <EditImage />
      </Suspense>
    </>
  );
}
