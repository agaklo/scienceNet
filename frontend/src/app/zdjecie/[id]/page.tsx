import { Suspense } from "react";

import ImageDetail from "@/components/ImageDetail";

export default function ImagePage() {
  return (
    <Suspense fallback={<p className="muted">Ładowanie…</p>}>
      <ImageDetail />
    </Suspense>
  );
}
