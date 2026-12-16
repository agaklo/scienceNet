import { Suspense } from "react";

import SearchView from "@/components/SearchView";

export default function SearchPage() {
  return (
    <>
      <h1>Wyszukiwarka zdjęć NASA</h1>
      <Suspense fallback={<p className="muted">Ładowanie…</p>}>
        <SearchView />
      </Suspense>
    </>
  );
}
